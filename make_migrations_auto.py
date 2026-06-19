import subprocess
import time

p = subprocess.Popen(['python', 'manage.py', 'makemigrations', 'core', 'logistics'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

output = ""
while p.poll() is None:
    try:
        char = p.stdout.read(1)
    except Exception:
        break
    if not char:
        break
    output += char
    if output.endswith('[y/N] '):
        print(output, end='')
        p.stdin.write('y\n')
        p.stdin.flush()
        output = ""
    elif output.endswith('Select an option: '):
        print(output, end='')
        p.stdin.write('1\n')
        p.stdin.flush()
        output = ""
    elif output.endswith('>>> '):
        print(output, end='')
        # Use timezone.now for datetime, "" for strings
        if 'start_date' in output or 'end_date' in output or 'datetime' in output:
            p.stdin.write('timezone.now\n')
        else:
            p.stdin.write('""\n')
        p.stdin.flush()
        output = ""

remaining = p.stdout.read()
if remaining:
    print(remaining)
p.wait()
print(f"Finished with exit code {p.returncode}")
