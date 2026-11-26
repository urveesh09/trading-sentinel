"""Operator launcher:own processes below normal priority;no host/service changes."""
import ctypes,importlib,sys
from pathlib import Path


def priority():
    if sys.platform=='win32':
        from ctypes import wintypes
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.GetCurrentProcess.restype=wintypes.HANDLE
        kernel.SetPriorityClass.argtypes=(wintypes.HANDLE,wintypes.DWORD)
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(),0x00004000):raise ctypes.WinError(ctypes.get_last_error())


priority()  # Windows spawn children inherit below-normal priority too.

if __name__=='__main__':
    name,action=sys.argv[1:3]
    allowed={'run35':{'counts','parity','prepare','score'},'verify35':{'main'},'stress35':{'main'},
             'diagnostics35':{'main'},'report35':{'main'},'labels35':{'build'}}
    assert name in allowed and action in allowed[name]
    assert (Path(__file__).parent/(name+'.py')).is_file()
    module=importlib.import_module(name);args=[int(x) for x in sys.argv[3:]]
    getattr(module,action)(*args)
