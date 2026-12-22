from if_oxygen.director import direct
def test_director_uses_60fps_and_covers_timeline():
    p=direct("A man runs. He sees a box. Explosion.",3.0,60)
    assert p.fps==60 and p.duration_frames==180
    assert p.beats[0].start_frame==0 and p.beats[-1].end_frame==180
def test_impact_effect():
    assert any(e["type"]=="impact" for e in direct("Explosion!",1.0,60).effects)
