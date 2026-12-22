import argparse
from .planner import plan
from .render.cinematic import render_demo

def main():
    p=argparse.ArgumentParser(prog="if-oxygen")
    p.add_argument("--duration",type=float,default=8.0)
    p.add_argument("--output",default="build/if-oxygen-demo.mp4")
    a=p.parse_args()
    tl=plan(a.duration,60)
    print(f"timeline: {tl.duration_frames} frames @ {tl.fps} FPS")
    render_demo(a.output,a.duration)
    print(a.output)

if __name__ == "__main__": main()
