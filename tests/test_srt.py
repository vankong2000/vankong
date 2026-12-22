from if_oxygen.srt import parse_srt, duration

def test_srt_duration():
    cues=parse_srt("1\\n00:00:00,000 --> 00:00:02,500\\nHello")
    assert len(cues)==1
    assert duration(cues)==2.5
