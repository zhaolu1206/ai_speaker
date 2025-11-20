import subprocess, shutil
def play(path):
    if shutil.which("paplay"):
        subprocess.run(["paplay", path])
        return
    if shutil.which("mpv"):
        subprocess.run(["mpv","--no-terminal", path])
        return
    if shutil.which("ffplay"):
        subprocess.run(["ffplay","-nodisp","-autoexit", path])
        return
    raise Exception("no player")
