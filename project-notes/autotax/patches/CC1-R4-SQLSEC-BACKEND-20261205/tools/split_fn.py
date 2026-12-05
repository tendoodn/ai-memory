# Extract one CREATE FUNCTION statement (dollar-quoted body) from a SQL file. usage: split_fn.py <sql> <name> <out>
import re, sys
src, name, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read().replace('\r\n', '\n')
i = s.index('CREATE OR REPLACE FUNCTION public.' + name + '(')
m = re.compile(r'AS (\$[A-Za-z_]*\$)').search(s, i)
tag = m.group(1)
j = s.index(tag, m.end()) + len(tag)
open(out, 'w', encoding='utf-8', newline='\n').write(s[i:j] + '\n')
