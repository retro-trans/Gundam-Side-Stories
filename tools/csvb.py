"""Read and rebuild the CSVBv4.3 language tables (hash key -> UTF-8 string)."""
import struct

HEADER = struct.Struct(">8s5I4x")          # magic, tables, types, pool, end, end2
TABLE = struct.Struct(">20s5I")            # name, rows, stride, columns, 0, row data


class LangTable:
    def __init__(self, data):
        self.data = data  # the Taiwan and Hong Kong files carry zero padding after the pool
        magic, count, self.types, self.pool, end, end2 = HEADER.unpack_from(data)
        self.end = end
        name, nrow, stride, ncol, _, start = TABLE.unpack_from(data, 0x20)
        if magic != b"CSVBv4.3" or count != 1 or end != end2 or end > len(data) or any(data[end:]):
            raise ValueError("Unsupported CSVB header")
        if name.rstrip(b"\0") != b"GA_LANGUAGE2" or (stride, ncol) != (12, 3):
            raise ValueError(f"Not a language table: {name}")
        self.start = start
        self.rows = []
        for i in range(nrow):
            key, off, idx = struct.unpack_from(">III", data, start + i * 12)
            at = self.pool + off
            self.rows.append((key, off, idx, data[at:data.index(b"\0", at)].decode("utf-8")))

    def rebuild(self, texts=None):
        """Lay the string pool out again in original order; `texts` maps row index -> string."""
        texts = texts or {}
        order = sorted(range(len(self.rows)), key=lambda i: self.rows[i][1])
        head = bytearray(self.data[:self.pool])
        pool = bytearray(self.data[self.pool:self.pool + (self.rows[order[0]][1] if order else 0)])
        shared = {}
        for i in order:
            key, off, idx, old = self.rows[i]
            new = texts.get(i, old)
            if "\0" in new:
                raise ValueError(f"NUL in row {i}")
            where = shared.get((off, new))
            if where is None:
                where = shared[off, new] = len(pool)
                raw = new.encode("utf-8")
                pool += raw + bytes(4 - len(raw) % 4)
            struct.pack_into(">I", head, self.start + i * 12 + 4, where)
        out = head + pool
        struct.pack_into(">II", out, 0x14, len(out), len(out))
        out += bytes(max(0, len(self.data) - len(out)) if len(self.data) != self.end else 0)
        return bytes(out)
