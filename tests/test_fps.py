from if_oxygen.timeline import sec_to_frame

def test_sixty_fps():
    assert sec_to_frame(1.0, 60) == 60
    assert sec_to_frame(2.5, 60) == 150
