import subprocess,sys,pathlib,tempfile
here=pathlib.Path(__file__).parent
def run(*a): return subprocess.run([sys.executable,str(here/"contrast_guard.py"),*a],capture_output=True,text=True)
n=0
def check(cond,label):
    global n; n+=1; assert cond,label
check(run().returncode==0,"clean palette passes")
check(run(str(here)).returncode==0,"own palette dir exempt by path")
R1=[".a{color:#CA2}",".a{color:#C9A227FF}",".a{color:rgb(201,162,39)}",
    "final c=Color.fromRGBO(201,162,39,1);","final c=Color.fromARGB(255,201,162,39);",
    "final c=0xFFC9A227;","final c=Color(0xFFC9A227);",".a{color:#C9A227}"]
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)
    for i,s in enumerate(R1):
        f=d/f"probe{i}.dart"; f.write_text(s+"\n")
        check(run(str(d)).returncode==1,f"R1 caught: {s}")
        f.unlink()
    # R2: palette-named file OUTSIDE palette dir is not exempt
    (d/"palette.dart").write_text("final c=Color(0xFFC9A227);\n")
    check(run(str(d)).returncode==1,"R2 foreign palette.dart flagged")
    (d/"palette.dart").unlink()
    (d/"palette.css").write_text(".a{color:#C9A227}\n")
    check(run(str(d)).returncode==1,"R2 foreign palette.css flagged")
    (d/"palette.css").unlink()
    # R2: .scss and .ts scanned
    (d/"x.scss").write_text(".a{color:#C9A227}\n")
    check(run(str(d)).returncode==1,"R2 .scss scanned")
    (d/"x.scss").unlink()
    (d/"x.ts").write_text("export const c='#C9A227';\n")
    check(run(str(d)).returncode==1,"R2 .ts scanned")
    (d/"x.ts").unlink()
    (d/"clean.dart").write_text("final c=MajlisPalette.gold500;\n")
    check(run(str(d)).returncode==0,"clean tree passes")
    check(run(str(d/"missing")).returncode==2,"missing path fail-closed exit 2")
print(f"{n}/{n} tests passed")
