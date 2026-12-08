'use strict';
// Regression tests for the short test tone's route ownership, timeout and failed/late connections.
const assert = require('assert');
const { Core } = require('../apps/lfb_enginesound/core');
function make(connect) {
    const sent = [], disconnected = [];
    let t = 1000;
    const core = new Core({settings: {get: () => undefined}, log: {info() {},warn() {}},
        daemon: {send: (line) => sent.push(line), shm: null},
        route: {connect, disconnect: () => {disconnected.push(true); return Promise.resolve();}}, now: () => t});
    return {core,sent,disconnected,advance: (dt) => { t += dt; }};
}
const flush = () => new Promise(resolve => setImmediate(resolve));
(async () => {
    let resolve;
    const a=make(() => new Promise(r=> { resolve=r; }));
    a.core.test(); a.core.test();
    assert(!a.sent.some(l=>l.startsWith('TONE ')));
    resolve(true); await flush();
    assert.equal(a.sent.filter(l=>l.startsWith('TONE ')).length,1);
    assert.equal(a.core.testUntil,5200); // 4.2s after route connected, not the old 11s
    a.core.endTest();
    assert(!a.core.testRoute && !a.core.testTimer && !a.core.routed);
    assert(a.sent.includes('OUT none') && a.disconnected.length===1);
    const b=make(()=>Promise.resolve(false)); b.core.test(); await flush();
    assert(!b.sent.some(l=>l.startsWith('TONE ')) && !b.core.testRoute && !b.core.routed);
    const c=make(()=>new Promise(r=>{resolve=r;})); c.core.test(); c.core.endTest(); resolve(true); await flush();
    assert(!c.sent.some(l=>l.startsWith('TONE ')) && !c.core.testTimer);
    const d=make(()=>new Promise(r=>{resolve=r;})); d.core.test(); d.advance(12000); d.core.tick(); resolve(true); await flush();
    assert(!d.sent.some(l=>l.startsWith('TONE ')) && !d.core.testRoute);
    console.log('Tone route: duplicate, success, failure, late response, expiry PASS');
})().catch(e=>{ console.error(e);process.exit(1); });
