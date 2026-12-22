from if_oxygen.timeline import sec_to_frame, frame_to_sec

def test_frame_roundtrip():
    assert sec_to_frame(2.5)==150
    assert frame_to_sec(150)==2.5
