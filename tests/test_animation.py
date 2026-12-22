from if_oxygen.animation import KeyPose,bake
def test_frame_bake_is_contiguous():
    frames=bake(0,60,[KeyPose(0,"idle"),KeyPose(30,"run"),KeyPose(60,"idle")])
    assert len(frames)==60 and frames[0].frame==0 and frames[-1].frame==59
