/* Exercise the exact ALSA writer without opening a car or sound card. */
#include "out_alsa.c"
#include <assert.h>
#include <limits.h>

typedef struct {
    long delay, next;
    int recover_ok, recovered;
    unsigned channels, count;
    int16_t samples[4096];
} Fake;
static long fake_write(void *v, const void *buf, unsigned long n) {
    Fake *f = v;
    long r = f->next == LONG_MAX ? (long)n : f->next;
    f->next = LONG_MAX;
    if (r < 0) return r;
    if ((unsigned long)r > n) r = (long)n;
    assert(f->count + r * f->channels <= 4096);
    memcpy(f->samples + f->count, buf, (size_t)r * f->channels * sizeof(int16_t));
    f->count += (unsigned)r * f->channels;
    f->delay += r;
    return r;
}
static int fake_delay(void *v, long *n) { *n = ((Fake *)v)->delay; return 0; }
static int fake_recover(void *v, int err, int silent) {
    Fake *f = v; (void)err; (void)silent;
    f->recovered++; f->delay = 0;
    return f->recover_ok ? 0 : -1;
}
static int fake_close(void *v) { (void)v; return 0; }
static const char *fake_error(int e) { (void)e; return "simulated error"; }
static void init(Alsa *a, Fake *f, unsigned rate, unsigned channels) {
    memset(a, 0, sizeof(*a)); memset(f, 0, sizeof(*f));
    f->channels = channels; f->delay = 100; f->next = LONG_MAX; f->recover_ok = 1;
    a->pcm = f; a->rate = rate; a->channels = channels; a->div = rate == 24000 ? 2 : 1;
    a->target = a->buffer = a->keep = 512; a->started = 1; a->expect = -1;
    a->stat_at = 100; a->rep_at = 100; a->low = -1;
    a->write = fake_write; a->delay = fake_delay; a->recover = fake_recover;
    a->drop = a->close = fake_close; a->error = fake_error;
    decimator(a);
}
static void compare(unsigned rate, unsigned channels) {
    Alsa a, ref; Fake f, g; int16_t data[512]; unsigned i;
    init(&a,&f,rate,channels); init(&ref,&g,rate,channels);
    for (i=0;i<512;i++) data[i]=(int16_t)(i*17-3000);
    alsa_write(&ref,data,256,1.0);
    f.next = 3; alsa_write(&a,data,256,1.0);
    assert(a.pending_count == 256U/(unsigned)a.div-3 && a.short_writes == 1);
    f.next = -EAGAIN; assert(alsa_room(&a,"fake",1.01)==0);
    assert(a.pending_count == 256U/(unsigned)a.div-3);
    f.next = 0; assert(alsa_room(&a,"fake",1.02)==0);
    f.next = -EINTR; assert(alsa_room(&a,"fake",1.03)==0);
    f.next = 2; assert(alsa_room(&a,"fake",1.04)==0);
    assert(a.pending_count == 256U/(unsigned)a.div-5);
    assert(alsa_room(&a,"fake",1.05)>0 && a.pending_count==0);
    assert(f.count==g.count && memcmp(f.samples,g.samples,f.count*sizeof(int16_t))==0);
    assert(a.taken==ref.taken);
}
int main(void) {
    Alsa a; Fake f; int16_t data[512]; unsigned i;
    compare(48000,2); compare(48000,1); compare(24000,1); compare(24000,2);
    init(&a,&f,48000,2); for (i=0;i<512;i++) data[i]=12000;
    f.next=-EPIPE; alsa_write(&a,data,256,1.0);
    assert(f.recovered==1 && a.xruns==1 && a.pending_count==0 && a.fade_left==576 && !a.started);
    assert(alsa_room(&a,"fake",1.01)==512);
    alsa_write(&a,data,256,1.02);
    assert(f.samples[0]==0 && f.samples[510]>0 && f.samples[510]<12000);
    assert(a.fade_left==320);
    f.recover_ok=0; f.next=-EPIPE; alsa_write(&a,data,256,1.03);
    assert(!a.pcm && a.pending_count==0 && a.retry>1.03);
    /* Queue empties without an explicit XRUN: discard stale tail, restart fade. */
    init(&a,&f,24000,1); f.next=2; alsa_write(&a,data,256,1.0);
    f.delay=0; assert(alsa_room(&a,"fake",1.01)>0);
    assert(a.empties==1 && a.pending_count==0 && a.fade_left==288);
    puts("ALSA: partial writes, EAGAIN/EINTR, mono/stereo, XRUN, empty queue, fade and reconnect PASS");
    return 0;
}
