# Launch-day breaking-news post. Run from the repo root: python3 launch/ready/L-breaking/build.py
import sys; sys.path.insert(0,"kit"); import build_w2_formats as B
BN=[
 {"src":"city_traffic_night_13071301.mp4","ss":2,"dur":3.2,"chyron":("LIVE","1:12 a.m.","BREAKING","the 2 a.m. brain has competition.","DEVELOPING: it fits in a phone · SOURCE: 2 a.m. brain")},
 {"src":"rain_window_streetlamp_4458918.mp4","ss":2,"dur":3.0,"chyron":("LIVE","1:14 a.m.","BREAKING","brain requests to check their location. request: logged, not acted on.","DEVELOPING: fear written down · SOURCE: 2 a.m. brain")},
 {"src":"night_4am_clock_6943542.mp4","ss":9,"dur":3.0,"chyron":("LIVE","1:16 a.m.","BREAKING","the fear has been sealed till morning. brain is furious.","DEVELOPING: the alarm, not a fire · SOURCE: 2 a.m. brain")},
 {"src":"morning_coffee_window_14346476.mp4","ss":2,"dur":3.8,"wordmark":True,"chyron":("UPDATE","9:00 a.m.","UPDATE","dubi is on the app store. search dubi.","STATUS: live · SOURCE: the app store")},
]
B.breaking(BN,"launch/ready/L-breaking/video.mp4")
