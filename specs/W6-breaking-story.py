import sys,os; sys.path.insert(0,"kit"); import build_w2_formats as B
BN=[
 {"src":"city_traffic_night_13071301.mp4","ss":2,"dur":3.2,"chyron":("LIVE","10:14 p.m.","BREAKING","they viewed your story. your 9:50 text is still unread.","DEVELOPING: story viewed · SOURCE: 2 a.m. brain")},
 {"src":"rain_window_streetlamp_4458918.mp4","ss":2,"dur":2.8,"chyron":("LIVE","11:02 p.m.","BREAKING","they have now viewed a second story. text: still unread.","DEVELOPING: drafting a third story · SOURCE: 2 a.m. brain")},
 {"src":"night_4am_clock_6943542.mp4","ss":9,"dur":2.8,"chyron":("LIVE","12:37 a.m.","BREAKING","theory: they watch stories to avoid your text.","DEVELOPING: dubi has the phone · SOURCE: 2 a.m. brain")},
 {"src":"morning_coffee_window_14346476.mp4","ss":2,"dur":3.8,"wordmark":True,"chyron":("UPDATE","9:02 a.m.","UPDATE","they replied: \"saw it on the train. answered it in my head. sorry.\"","STATUS: case dismissed · SOURCE: the actual text")},
]
B.breaking(BN,"2026-12/W6-breaking-story.mp4")
