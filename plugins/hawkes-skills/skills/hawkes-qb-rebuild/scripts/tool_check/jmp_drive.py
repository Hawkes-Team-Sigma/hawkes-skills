import win32com.client as W, os, sys, time
s = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
j = W.Dispatch('JMP.Application')
name = sys.argv[1]
target = os.path.join(s, sys.argv[2])
if os.path.exists(target):
    os.remove(target)
t0 = time.time()
j.RunJSLFile(os.path.join(s, name))
for _ in range(570):
    if os.path.exists(target):
        break
    time.sleep(1)
print('seconds', round(time.time() - t0), 'output', os.path.exists(target))
try:
    print(str(j.GetLogContents)[-2500:])
except Exception as e:
    print('no log:', e)
