"""Render the real test tone with every engine, count exactly three audible pulses."""
import array, json, os, subprocess, sys, tempfile, wave
from pathlib import Path
root = Path(__file__).resolve().parents[1]
car = '--car' in sys.argv
for engine in ('simulate', 'enhance', 'waveguide', 'replica'):
    binary = root / ('tool/lfb-enginesound/es-synth-' + engine if car else 'synth/' + engine + '/build/es-synth-host')
    command = ([os.environ['ES_TEST_LOADER']] if car and os.environ.get('ES_TEST_LOADER') else []) + [str(binary)]
    info = json.loads(subprocess.check_output(command+['--info'], timeout=10))
    assert len(info['presets'])==4 and info['sample_rate']==48000
    with tempfile.TemporaryDirectory() as t:
        wav = Path(t)/'tone.wav'
        subprocess.run(command+['--tone','wav:'+str(wav)], check=True, timeout=15)
        with wave.open(str(wav),'rb') as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getnframes())==(48000,2,2,108000)
            pcm = array.array('h',f.readframes(f.getnframes()))[::2]
        if sys.byteorder!='little': pcm.byteswap()
        peaks = [max(abs(v) for v in pcm[i:i+480]) for i in range(0,len(pcm),480)]
        active = [p>150 for p in peaks]
        starts = [i/100 for i,on in enumerate(active) if on and (i==0 or not active[i-1])]
        ends = [(i+1)/100 for i,on in enumerate(active) if on and (i==len(active)-1 or not active[i+1])]
        assert len(starts)==len(ends)==3, (engine,starts,ends)
        assert all(abs(a-b)<0.04 for a,b in zip(starts,[.20,.65,1.10])), (engine, starts)
        assert all(.07<=b-a<=.14 for a,b in zip(starts,ends)),(starts,ends)
        assert max(peaks)<10000 and max(peaks[-50:])<150
        print(engine, '3 pulses at',starts,'duration 2.25 s PASS')
