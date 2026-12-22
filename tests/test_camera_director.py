from if_oxygen.camera_director import bake
def test_camera_bake():
    frames=bake(0,60,"push_in")
    assert len(frames)==60 and frames[-1].zoom>frames[0].zoom
