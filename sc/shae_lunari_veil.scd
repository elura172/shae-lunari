/*
 * Shae'Lunari Veil — SuperCollider Live OSC Receiver (port 57120)
 *
 * Launch headless or in SuperCollider IDE:
 *   /Applications/SuperCollider.app/Contents/MacOS/sclang sc/shae_lunari_veil.scd
 *
 * Listens for Shae'Lunari OSC messages:
 *   /shaelunari/tone     [hz, amp, dur, pan, hand]
 *   /shaelunari/chord    [amp, dur, hand, hz1, hz2, ...]
 *   /shaelunari/weather  [shae, elsu, vor, su, kael, eire, lun, miru, velun, phase, dominant]
 *   /shaelunari/pause    [dur]  (Velun'Khora 53.5 Hz obsidian hush)
 */

(
s = Server.local;
s.options.inDevice = nil;
s.options.numInputBusChannels = 0;

s.waitForBoot({
    // Silk-Hand (warm curved sine + binaural pair) vs Ash-Hand (charcoal triangle + gentle rasp)
    SynthDef(\shaeTone, { |freq = 107, amp = 0.2, dur = 1.8, pan = 0.0, ash = 0.0|
        var env, detune, silkSig, ashSig, sig, cutoff;
        env = EnvGen.kr(Env.sine(dur.max(0.15)), doneAction: 2);
        detune = freq * 0.004;
        silkSig = (SinOsc.ar([freq, freq + detune]) * 0.78)
                + (SinOsc.ar([freq * 2, (freq * 2) + detune]) * 0.16)
                + (SinOsc.ar(freq * 3) * 0.06);
        ashSig  = (VarSaw.ar([freq, freq - detune], 0, 0.35) * 0.65)
                + (SinOsc.ar(freq * 1.5) * 0.25)
                + (BPF.ar(PinkNoise.ar(0.08), freq * 2, 0.2));
        sig = XFade2.ar(silkSig, ashSig, (ash * 2) - 1);
        cutoff = LinExp.kr(ash, 0, 1, freq * 6, freq * 3.5).clip(180, 12000);
        sig = LPF.ar(sig, cutoff);
        sig = Balance2.ar(sig[0], sig[1], pan) * env * amp;
        Out.ar(0, sig);
    }).add;

    // Velun'Khora subterranean hush bell (53.5 Hz sub-octave of Om'Mir)
    SynthDef(\velunPause, { |dur = 1.4, amp = 0.16|
        var env = EnvGen.kr(Env([0, 1, 0], [dur * 0.35, dur * 0.65], \sine), doneAction: 2);
        var sig = (SinOsc.ar([53.5, 54.0]) * 0.8 + SinOsc.ar(107.0) * 0.2).tanh;
        Out.ar(0, sig * env * amp);
    }).add;

    s.sync;

    OSCdef(\shaeToneRx, { |msg|
        var freq = msg[1].asFloat.clip(30, 4000);
        var amp  = msg[2].asFloat.clip(0.01, 0.5);
        var dur  = msg[3].asFloat.clip(0.1, 16.0);
        var pan  = msg[4].asFloat.clip(-1.0, 1.0);
        var ash  = if(msg[5].asString == "ash", { 1.0 }, { 0.0 });
        Synth(\shaeTone, [\freq, freq, \amp, amp, \dur, dur, \pan, pan, \ash, ash]);
        ("[Shae'Lunari OSC] tone % Hz (%-hand, %s)".format(freq.round(0.01), msg[5], dur)).postln;
    }, '/shaelunari/tone');

    OSCdef(\shaeChordRx, { |msg|
        var amp   = msg[1].asFloat.clip(0.01, 0.45);
        var dur   = msg[2].asFloat.clip(0.2, 20.0);
        var ash   = if(msg[3].asString == "ash", { 1.0 }, { 0.0 });
        var freqs = msg.copyRange(4, msg.size - 1).collect(_.asFloat);
        var voiceAmp = amp / freqs.size.max(1);
        freqs.do { |f, idx|
            var pan = if(freqs.size > 1, { idx.linlin(0, freqs.size - 1, -0.55, 0.55) }, { 0.0 });
            Synth(\shaeTone, [\freq, f.clip(30, 4000), \amp, voiceAmp, \dur, dur, \pan, pan, \ash, ash]);
        };
        ("[Shae'Lunari OSC] chord % Hz (%-hand)".format(freqs.collect(_.round(0.1)), msg[3])).postln;
    }, '/shaelunari/chord');

    OSCdef(\shaeWeatherRx, { |msg|
        var velun = msg[9].asFloat;
        var eire  = msg[6].asFloat;
        var phase = msg[10].asString;
        var dom   = msg[11].asString;
        var baseHz = (107.0 * (1.0 + (eire * 0.5) - (velun * 0.25))).clip(53.5, 432.0);
        Synth(\shaeTone, [\freq, baseHz, \amp, 0.12, \dur, 2.4, \pan, 0.0, \ash, velun]);
        ("[Shae'Lunari OSC] weather -> % (% | base % Hz)".format(dom, phase, baseHz.round(0.1))).postln;
    }, '/shaelunari/weather');

    OSCdef(\shaePauseRx, { |msg|
        var dur = msg[1].asFloat.clip(0.3, 8.0);
        Synth(\velunPause, [\dur, dur]);
        ("[Shae'Lunari OSC] Velun'Khora pause (%s)".format(dur)).postln;
    }, '/shaelunari/pause');

    "⟁ Shae'Lunari SuperCollider Veil listening on OSC UDP port 57120 ☽ ✦ ☾".postln;
});
)
