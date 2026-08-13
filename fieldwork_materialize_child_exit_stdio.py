from pathlib import Path

p = Path('src/tini.c')
text = p.read_text()
replacements = {
'''\t\tif (isolate_child()) {\n\t\t\treturn 1;\n\t\t}\n''': '''\t\tif (isolate_child()) {\n\t\t\t_exit(1);\n\t\t}\n''',
'''\t\tif (restore_signals(sigconf_ptr)) {\n\t\t\treturn 1;\n\t\t}\n''': '''\t\tif (restore_signals(sigconf_ptr)) {\n\t\t\t_exit(1);\n\t\t}\n''',
'''\t\tPRINT_FATAL("exec %s failed: %s", argv[0], strerror(errno));\n\t\treturn status;\n''': '''\t\tPRINT_FATAL("exec %s failed: %s", argv[0], strerror(errno));\n\t\t_exit(status);\n''',
}
for old, new in replacements.items():
    if text.count(old) != 1:
        raise SystemExit(f'anchor count={text.count(old)} for {old!r}')
    text = text.replace(old, new, 1)
if text.count('_exit(') != 3:
    raise SystemExit(f'_exit count={text.count("_exit(")}, want 3')
p.write_text(text)

p = Path('test/run_inner_tests.py')
text = p.read_text()
anchor = '''    tests = [([proxy, tini], {})]\n'''
if text.count(anchor) != 1:
    raise SystemExit(f'test anchor count={text.count(anchor)}')
addition = '''    if not args_disabled:\n        print("Running failed exec stdio test")\n        p = subprocess.Popen(\n            [tini, "/definitely/missing-tini-command"],\n            env=dict(os.environ, TINI_SUBREAPER="1", TINI_VERBOSITY="4"),\n            stdout=subprocess.PIPE,\n            stderr=subprocess.PIPE,\n            universal_newlines=True,\n        )\n        out, err = p.communicate()\n        ret = p.wait()\n        assert ret == 127, "Missing-command exit code was %s, expected 127" % ret\n        assert out.count("Registered as child subreaper") == 1, (\n            "Pre-fork subreaper output was flushed more than once: %r" % out\n        )\n        assert "exec /definitely/missing-tini-command failed" in err, (\n            "Missing exec failure diagnostic: %r" % err\n        )\n\n'''
p.write_text(text.replace(anchor, addition + anchor, 1))
