#define _POSIX_C_SOURCE 200809L
#include "out_alsa.h"
#include <dlfcn.h>
#include <errno.h>
#include <math.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int load(Alsa *a) {
#define GET(field, name)                                                                                     \
    do {                                                                                                     \
        void *sym = dlsym(a->lib, name);                                                                     \
        memcpy(&a->field, &sym, sizeof(sym));                                                                \
        if (!sym) return 0;                                                                                  \
    } while (0)
    a->lib = dlopen("libasound.so.2", RTLD_NOW | RTLD_LOCAL);
    if (!a->lib) return 0;
    GET(open, "snd_pcm_open");
    GET(params, "snd_pcm_set_params");
    GET(write, "snd_pcm_writei");
    GET(recover, "snd_pcm_recover");
    GET(close, "snd_pcm_close");
    GET(drop, "snd_pcm_drop");
    GET(delay, "snd_pcm_delay");
    GET(error, "snd_strerror");
    GET(get_params, "snd_pcm_get_params");
    return 1;
}

static void drop_pcm(Alsa *a, double retry_at) {
    if (a->pcm) {
        a->drop(a->pcm);
        a->close(a->pcm);
        a->pcm = 0;
    }
    a->pending_pos = a->pending_count = 0;
    a->retry = retry_at;
}

void alsa_close(Alsa *a) {
    drop_pcm(a, 0);
    if (a->lib) {
        dlclose(a->lib);
        a->lib = 0;
    }
}

/* Real-time scheduling for this process (round robin, the lowest priorities): the car's overlay channels have a
 * buffer of 21 ms, and at normal priority the head unit keeps us waiting longer than that when it is busy (the
 * camera while parking), which is heard as crackle. Needs the service's LimitRTPRIO; refused, it plays as before.
 * Said in a line after every "connected" (the service keeps it for the app's Audio page). */
#define ALSA_RT_PRIO 2
static void realtime(Alsa *a) {
    if (!a->rt) {
#ifdef __linux__
        struct sched_param sp;
        memset(&sp, 0, sizeof(sp));
        sp.sched_priority = ALSA_RT_PRIO;
        a->rt = sched_setscheduler(0, SCHED_RR, &sp) == 0 ? 1 : -1;
        a->rt_errno = errno;
#else
        a->rt = -1, a->rt_errno = ENOSYS; /* (a development computer) */
#endif
    }
    if (a->rt > 0) fprintf(stderr, "alsa: priority realtime %d\n", ALSA_RT_PRIO);
    else fprintf(stderr, "alsa: priority normal (realtime refused: %s)\n", strerror(a->rt_errno));
}

/* The device's own format, from a SmartX endpoint's name: ..._CF_<kHz>_<MONO|STEREO...>; else 48 kHz stereo. */
static void format_of(const char *dev, unsigned *rate, unsigned *channels) {
    const char *p = strstr(dev, "_CF_");
    char *end;
    *rate = 48000, *channels = 2;
    if (!p) return;
    if (strtol(p + 4, &end, 10) == 24) *rate = 24000;
    if (strstr(end, "MONO")) *channels = 1;
}

/* The 2:1 decimator's low-pass: windowed sinc (Blackman), cut-off 11 kHz at 48 kHz: flat to ~8 kHz, 70 dB down from
 * ~14 kHz, so nothing audible folds back below 10 kHz at 24 kHz. */
static void decimator(Alsa *a) {
    double sum = 0;
    int k;
    for (k = 0; k < ALSA_FIR; k++) {
        double m = k - (ALSA_FIR - 1) / 2., x = 2 * 3.141592653589793 * 11000. / 48000. * m;
        double w = .42 - .5 * cos(2 * 3.141592653589793 * k / (ALSA_FIR - 1)) + .08 * cos(4 * 3.141592653589793 * k / (ALSA_FIR - 1));
        a->fir[k] = (float)((m == 0 ? 1 : sin(x) / x) * w);
        sum += a->fir[k];
    }
    for (k = 0; k < ALSA_FIR; k++) a->fir[k] = (float)(a->fir[k] / sum);
    memset(a->ring, 0, sizeof(a->ring));
    a->ring_pos = a->phase = 0;
}

static int open_pcm(Alsa *a, const char *dev, double now) {
    unsigned us = 96000, rate, channels;
    const char *env = getenv("ES_ALSA_US");
    int e;
    if (now < a->retry) return 0;
    a->retry = now + 2;
    if (env) {
        long x = strtol(env, 0, 10);
        if (x >= 16000 && x <= 200000) us = (unsigned)x;
    }
    if (!a->lib && !load(a)) {
        fprintf(stderr, "alsa: libasound unavailable; retry in 2s\n");
        alsa_close(a);
        a->retry = now + 2;
        return 0;
    }
    e = a->open(&a->pcm, dev, 0 /* PLAYBACK */, 1 /* SND_PCM_NONBLOCK */);
    /* S16_LE = 2, RW_INTERLEAVED = 3, soft resample on: the endpoint's own format; if the device refuses it,
     * 48 kHz stereo (an ALSA plug in front converts) */
    format_of(dev, &rate, &channels);
    if (e >= 0) {
        e = a->params(a->pcm, 2, 3, channels, rate, 1, us);
        if (e < 0 && us != 64000) {
            e = a->params(a->pcm, 2, 3, channels, rate, 1, 64000);
            if (e >= 0) us = 64000;
        }
        if (e < 0 && (rate != 48000 || channels != 2)) {
            fprintf(stderr, "alsa: %s: %u Hz %u ch refused (%s); trying 48000 Hz stereo\n", dev, rate, channels, a->error(e));
            rate = 48000, channels = 2;
            e = a->params(a->pcm, 2, 3, channels, rate, 1, us);
            if (e < 0 && us != 64000) {
                e = a->params(a->pcm, 2, 3, channels, rate, 1, 64000);
                if (e >= 0) us = 64000;
            }
        }
    }
    if (e < 0) {
        fprintf(stderr, "alsa: %s: %s; retry in 2s\n", dev, a->error(e));
        if (a->pcm) {
            a->close(a->pcm);
            a->pcm = 0;
        }
        return 0;
    }
    /* Stability preset: keep the actual negotiated buffer full from the beginning. SmartX can negotiate a
     * smaller fixed size; the larger request does not override the endpoint. ES_ALSA_KEEP remains an override. */
    {
        unsigned long buffer = 0, period = 0;
        const char *k = getenv("ES_ALSA_KEEP");
        a->rate = rate, a->channels = channels, a->div = rate == 24000 ? 2 : 1;
        decimator(a);
        if (a->get_params(a->pcm, &buffer, &period) < 0 || buffer < 256) buffer = (unsigned long)us * (rate / 1000) / 1000, period = 0;
        a->buffer = (long)buffer;
        a->keep = (long)buffer;
        a->pending_pos = a->pending_count = 0;
        a->fade_total = a->fade_left = rate * 12 / 1000;
        a->short_writes = 0;
        if (k) {
            long x = strtol(k, 0, 10);
            if (x >= 256 && x <= a->buffer) a->keep = x;
        }
        a->target = a->buffer;
        a->started = 0;
        a->expect = -1;
        a->taken = a->refused = 0;
        a->stat_at = now + 2;
        a->stat_state = 0;
        a->xruns = a->empties = a->rep_n = 0, a->low = -1, a->dry = 0;
        a->rep_at = a->run_at = 0, a->rep_queue = 0;
        a->last = 0, a->gap = 0;
    }
    fprintf(stderr, "alsa: connected %s (%u Hz, %s, %ld frames buffer, %ld kept queued)\n", dev, a->rate,
            a->channels == 1 ? "mono" : "stereo", a->buffer, a->keep);
    realtime(a);
    return 1;
}

/* One line when it changes (the service keeps it for the app's Audio page): does the device take our frames?
 * A SmartX endpoint only takes them while the AudioManager has its source connected. */
static void status(Alsa *a, double now) {
    int state;
    if (now < a->stat_at) return;
    a->stat_at = now + 2;
    state = a->taken >= 48000 ? 1 : 2; /* 2 s at 48 kHz = 96000 frames when it plays */
    if (state != a->stat_state) {
        a->stat_state = state;
        fprintf(stderr, state == 1 ? "alsa: playing (the device takes the sound)\n"
                                   : "alsa: nobody reads this device (its audio source is not connected)\n");
    }
    a->taken = a->refused = 0;
}

/* A dropout (the device reported an underrun, or its queue ran empty while it played): from now the whole buffer is
 * kept queued, a period more than the low-latency target. */
static void dropout(Alsa *a) {
    a->low = -1, a->run_at = 0, a->rep_queue = 0; /* the queue's range is measured (and said) again */
    /* Old tail is no longer continuous after a real underrun. Discard only here, then fade fresh samples in. */
    a->pending_pos = a->pending_count = 0;
    a->fade_total = a->fade_left = a->rate * 12 / 1000;
    if (a->keep >= a->buffer) return;
    a->keep = a->buffer;
    if (a->started) a->target = a->keep;
    fprintf(stderr, "alsa: dropout: the whole buffer (%ld frames) is kept queued from now\n", a->buffer);
}

/* The dropouts in a line when their number changed (at most every 5 s), and, 10 s into playback and 10 s after a
 * dropout, how far the queue went down. The service keeps both for the app's Audio page. */
static void report(Alsa *a, double now) {
    long n = a->xruns + a->empties;
    if (now < a->rep_at) return;
    if (n != a->rep_n) {
        fprintf(stderr, "alsa: dropouts %ld (%ld underruns, %ld times the queue was empty), longest wait %.0f ms; short writes %ld\n", n, a->xruns,
                a->empties, a->gap * 1000, a->short_writes);
        a->rep_n = n, a->rep_at = now + 5;
    } else if (!a->rep_queue && a->run_at > 0 && now >= a->run_at + 10 && a->low >= 0) {
        fprintf(stderr, "alsa: queue %ld to %ld of %ld frames, longest wait %.0f ms\n", a->low, a->target, a->buffer, a->gap * 1000);
        a->rep_queue = 1;
    }
}

static long flush_pending(Alsa *a, unsigned limit, double now);

long alsa_room(Alsa *a, const char *dev, double now) {
    long delay = 0;
    int e;
    if (!a->pcm && !open_pcm(a, dev, now)) return -1;
    e = a->delay(a->pcm, &delay);
    if (e < 0) {
        /* underrun (-EPIPE) or suspended: recover; whatever else: reopen */
        if (a->recover(a->pcm, e, 1) < 0) {
            if (now >= a->log_at) {
                fprintf(stderr, "alsa: %s; reconnecting\n", a->error(e));
                a->log_at = now + 2;
            }
            drop_pcm(a, now + 2);
            return -1;
        }
        a->xruns++, dropout(a);
        a->started = 0, a->target = a->buffer, a->expect = -1; /* recovered: stopped again until the buffer is full */
        a->last = 0;
        return a->target * a->div;
    }
    if (delay < 0) delay = 0;
    status(a, now);
    /* the queue went down by itself: the device takes frames, playback runs: from now one period less is kept */
    if (!a->started && a->expect >= 0 && delay < a->expect) a->started = 1, a->target = a->keep;
    if (a->started) {
        /* the longest time between two looks at the queue while it played: how long the system kept us waiting */
        if (a->last > 0 && now - a->last > a->gap) a->gap = now - a->last;
        a->last = now;
        if (a->run_at <= 0) a->run_at = now;
        if (a->low < 0 || delay < a->low) a->low = delay;
        /* nothing queued while it plays: the device found (or will find) no frames, an underrun it does not report */
        if (delay > 0) a->dry = 0;
        else if (!a->dry) a->dry = 1, a->empties++, dropout(a);
    }
    report(a, now);
    a->expect = delay;
    /* A short write or EAGAIN must be completed before synthesizing another block. No unbounded queue. */
    {
        long target = a->started ? a->target : a->buffer;
        long room = target > delay ? target - delay : 0;
        if (a->pending_count) {
            long wrote;
            if (!room) return 0;
            wrote = flush_pending(a, (unsigned)room, now);
            if (wrote < 0) return a->pcm ? 0 : -1;
            if (a->pending_count) return 0;
            room -= wrote;
        }
        return room > 0 ? room * a->div : 0;
    }
}

/* n engine frames (48 kHz stereo) in the device's format into out; returns the device frames. n <= ALSA_CHUNK. */
static unsigned convert(Alsa *a, const int16_t *in, unsigned n, int16_t *out) {
    unsigned i, m = 0;
    int c, k;
    if (a->div == 1) { /* 48 kHz mono */
        for (i = 0; i < n; i++) out[i] = (int16_t)((in[2 * i] + in[2 * i + 1]) / 2);
        return n;
    }
    for (i = 0; i < n; i++) {
        float l = in[2 * i], r = in[2 * i + 1];
        if (a->channels == 1) a->ring[0][a->ring_pos] = .5f * (l + r);
        else a->ring[0][a->ring_pos] = l, a->ring[1][a->ring_pos] = r;
        a->ring_pos = (a->ring_pos + 1) % ALSA_FIR;
        if ((a->phase ^= 1)) continue; /* every second frame gives one */
        for (c = 0; c < (int)a->channels; c++) {
            float y = 0;
            int p = a->ring_pos; /* the oldest sample */
            for (k = 0; k < ALSA_FIR; k++) {
                y += a->fir[k] * a->ring[c][p];
                if (++p == ALSA_FIR) p = 0;
            }
            out[m * a->channels + c] = (int16_t)lrintf(y > 32767 ? 32767 : y < -32768 ? -32768 : y);
        }
        m++;
    }
    return m;
}

/* One nonblocking attempt at the remaining tail. Frame accounting is in the device's format. */
static long flush_pending(Alsa *a, unsigned limit, double now) {
    unsigned n = a->pending_count < limit ? a->pending_count : limit;
    long r;
    if (!n) return 0;
    r = a->write(a->pcm, a->pending + a->pending_pos * a->channels, n);
    if (r >= 0) {
        if ((unsigned long)r > n) r = n; /* defensive: a driver must not claim more than requested */
        if ((unsigned long)r < n) a->short_writes++;
        a->taken += r * a->div;
        if (a->expect >= 0) a->expect += r;
        a->pending_pos += (unsigned)r;
        a->pending_count -= (unsigned)r;
        if (!a->pending_count) a->pending_pos = 0;
        return r;
    }
    if (r == -EAGAIN || r == -EINTR) { /* temporary: keep the converted samples, retry on the next room check */
        a->refused++;
        return 0;
    }
    if (a->recover(a->pcm, (int)r, 1) < 0) {
        if (now >= a->log_at) {
            fprintf(stderr, "alsa: %s; reconnecting\n", a->error((int)r));
            a->log_at = now + 2;
        }
        drop_pcm(a, now + 2);
        return -1;
    }
    a->xruns++, dropout(a);
    a->started = 0, a->target = a->buffer, a->expect = -1;
    a->last = 0;
    return -1;
}

void alsa_write(Alsa *a, const int16_t *buf, unsigned n, double now) {
    unsigned i, c, frames;
    if (!a->pcm || !n || n > ALSA_CHUNK || a->pending_count) return;
    if (a->rate == 48000 && a->channels == 2) {
        memcpy(a->pending, buf, n * 2 * sizeof(*buf));
        frames = n;
    } else frames = convert(a, buf, n, a->pending);
    /* The original speaker limiter stays upstream. A short fade after reconnect or XRUN only attenuates PCM. */
    for (i = 0; i < frames && a->fade_left; ++i, --a->fade_left) {
        long gain = (long)(a->fade_total - a->fade_left);
        for (c = 0; c < a->channels; ++c) {
            unsigned pos = i * a->channels + c;
            a->pending[pos] = (int16_t)((long)a->pending[pos] * gain / (long)a->fade_total);
        }
    }
    a->pending_pos = 0;
    a->pending_count = frames;
    (void)flush_pending(a, frames, now);
}
