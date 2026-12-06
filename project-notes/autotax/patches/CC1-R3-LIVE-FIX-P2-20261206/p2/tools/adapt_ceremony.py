"""ADAPTED transport only: Windows PG17 has no Unix socket here, so the isolated per-test cluster listens on 127.0.0.1."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]); s = p.read_text(encoding='utf-8')
reps = [
    (r'write("local all all trust\n")', r'write("host all all 127.0.0.1/32 trust\n")'),
    (r"listen_addresses=''\nunix_socket_directories='{self.dir}'\nport={port}", r"listen_addresses='127.0.0.1'\nport={port}"),
]
for a, b in reps:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s, encoding='utf-8', newline='')
print('adapted')
