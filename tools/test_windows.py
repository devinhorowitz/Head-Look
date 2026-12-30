"""The reader on real Windows memory: tools/fake_tracker.py writes, head_look_freetrack.script reads, through
kernel32 on both sides. Only on Windows; elsewhere it says so and passes. OpenTrack writes to the same
memory, so the test is left out while it runs."""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pretend_game import HERE, L, READER, check, near, run, source  # noqa: E402


def reads_what_is_sent():
    lua = L.LuaRuntime(unpack_returned_tuples=True)
    lua.execute("head_look = { add_reader = function(r) reader = r end } function RegisterScriptCallback() end function printf() end")
    lua.execute(source(READER) + "\non_game_start()")
    reader, pose = lua.globals().reader, lua.table()
    start = time.perf_counter()

    def poll(seconds, wanted):
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            if bool(reader.poll(pose, (time.perf_counter() - start) * 1000)) == wanted:
                return True
            time.sleep(0.01)
        return False

    check("nothing yet; is OpenTrack running?", not poll(0.5, True))
    check("nor for the options page", not reader.sends())
    sender = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(HERE, "fake_tracker.py"), "--yaw", "20", "--pitch", "10", "--seconds", "5"],
                              stdout=subprocess.DEVNULL)
    try:
        check("poses arrive", poll(4, True))
        near("sideways", pose.yaw, 20, 0.01)
        near("up", pose.pitch, 10, 0.01)
        check("the options page sees it", reader.sends())
        reader.close()
        check("also with no game loaded", reader.sends())
    finally:
        sender.wait()
    check("and stop", poll(2, False))
    check("the page sees that too", not reader.sends())
    reader.close()


if sys.platform != "win32":
    print("not run: it needs Windows")
elif "opentrack.exe" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
    print("NOT RUN: OpenTrack is running. Close it to test the reader on real memory.")
else:
    run([reads_what_is_sent], {})
