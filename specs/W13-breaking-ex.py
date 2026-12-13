import sys,os; sys.path.insert(0,"kit"); import build_w2_formats as B
BN=[
 {"src":"city_traffic_night_13071301.mp4","ss":2,"dur":3.2,"chyron":("LIVE","10:47 p.m.","BREAKING","they mentioned their ex is home for the holidays too.","DEVELOPING: same town · SOURCE: 2 a.m. brain")},
 {"src":"rain_window_streetlamp_4458918.mp4","ss":2,"dur":2.8,"chyron":("LIVE","11:31 p.m.","BREAKING","the town has one bar. analysts are concerned.","DEVELOPING: trust issues: loud · SOURCE: 2 a.m. brain")},
 {"src":"night_4am_clock_6943542.mp4","ss":9,"dur":2.8,"chyron":("LIVE","4:22 a.m.","BREAKING","theory: one bar, one ex, one very long night.","DEVELOPING: dubi has the phone · SOURCE: 2 a.m. brain")},
 {"src":"morning_coffee_window_14346476.mp4","ss":2,"dur":3.8,"wordmark":True,"chyron":("UPDATE","9:02 a.m.","UPDATE","they replied: \"my aunt made me wrap 30 presents. send tape.\"","STATUS: case dismissed · SOURCE: the actual text")},
]
B.breaking(BN,"2026-12/W13-breaking-ex.mp4")
