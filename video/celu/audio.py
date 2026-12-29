"""Sonido original sintetizado (sin samples ni música con derechos)."""
import numpy as np, wave, lcd
SR = 48000
def make(path, dur, z0, z1):
    n = int(dur*SR); out = np.zeros((n, 2)); rng = np.random.default_rng(7)
    def add(sig, t, g=1., pan=0.):
        i = int(t*SR); sig = sig[:max(0, n-i)]
        out[i:i+len(sig), 0] += sig*g*(1-max(pan, 0)); out[i:i+len(sig), 1] += sig*g*(1+min(pan, 0))
    T = lambda d: np.arange(int(d*SR))/SR
    def lp(x, k):   # suavizado en FFT
        F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(F/(1+(f/k)**4), len(x))
    def beep(f, d, g):
        t = T(d); return g*lp(np.sign(np.sin(2*np.pi*f*t))*.5+np.sin(2*np.pi*f*t)*.5, 5200)*np.minimum(1, np.minimum(t/.004, (d-t)/.012))
    # vibración sobre la pared + tono de mensaje
    t = T(.42); v = (np.sin(2*np.pi*165*t)+.6*np.sin(2*np.pi*330*t)+.4*rng.normal(size=len(t)))*(.6+.4*np.sin(2*np.pi*27*t)); add(lp(v, 900)*np.sin(np.pi*t/.42)**.5, lcd.S1, .16)
    for k, f in enumerate((1318.5, 1318.5, 1760)): add(beep(f, .085, .10), lcd.S1+.02+k*.13)
    # acercamiento
    d = z1-z0+.25; t = T(d); w = rng.normal(size=len(t)); m = (t/d)**2; add((lp(w, 500)*(1-m)+lp(w, 2600)*m)*np.sin(np.pi*np.minimum(t/d, 1))**2, z0-.05, .30)
    thump = lambda f, d: np.sin(2*np.pi*(f*T(d)+f*.09*(1-np.exp(-T(d)*28))))*np.exp(-T(d)*11)
    add(thump(52, .6), z1-.06, .5)
    # teclas
    for k in lcd.key_times():
        t = T(.03); c = lp(rng.normal(size=len(t)), 5500)*np.exp(-t*260)+.5*np.sin(2*np.pi*rng.uniform(1500, 1900)*t)*np.exp(-t*190); add(c, k, .17*rng.uniform(.75, 1.1), rng.uniform(-.2, .2))
    add(beep(1760, .05, .09), lcd.T_CHECK); add(beep(2349, .09, .09), lcd.T_CHECK+.06)
    for x in (lcd.S2, lcd.S3): add(thump(60, .4), x-.05, .32)
    # corte final: golpe y tres apoyos
    add(thump(44, 1.2), lcd.FIN, .75)
    for i, x in enumerate((.33, .5, .66)):
        t = T(.12); add(lp(rng.normal(size=len(t)), 1800)*np.exp(-t*55), lcd.FIN+x, .38, (-.3, .3, 0)[i]); add(thump(95, .2), lcd.FIN+x, .28)
    add(beep(1318.5, .08, .07), lcd.FIN+.78); add(beep(1760, .14, .07), lcd.FIN+.88)
    # colchón armónico y pulso
    for a, b, ch in ((0, lcd.FIN, (55, 110, 164.8, 220)), (lcd.FIN, dur, (73.4, 146.8, 220, 277.2, 369.99))):
        t = T(b-a); env = np.minimum(1, t/(1.2 if a == 0 else .25))*np.minimum(1, (b-a-t)/(.12 if a == 0 else 1.6))
        for q, f in enumerate(ch):
            for pan, de in ((-.5, .997), (.5, 1.003)): add(lp(2*((f*de*t) % 1)-1, 520)*env, a, .034, pan)
    for x in np.arange(3.2, dur-1.2, .5): add(thump(48, .3), x, .20 if x < lcd.FIN else .30)
    for x in np.arange(5.95, dur-1.2, .5):
        t = T(.04); h = rng.normal(size=len(t)); add((h-lp(h, 6000))*np.exp(-t*140), x, .035)
    out = np.tanh(out*1.5); out *= .80/abs(out).max(); f = int(.4*SR); out[-f:] *= np.linspace(1, 0, f)[:, None]
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes())
