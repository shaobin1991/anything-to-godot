(() => {
    const original = Math.random.bind(Math);
    window.portReplayRandom = {active: false, calls: [], frame: -1, scenario: 'combat', counts: {}};
    Math.random = () => {
        const state = window.portReplayRandom;
        if (state.active) {
            const lines = new Error().stack.split('\n');
            if (state.scenario === 'progression' && /randomRangeInt/.test(lines[3] || '')) {
                const scope = ['createEnemyPlane', 'createBulletProp', 'update'].find(name =>
                    (lines[4] || '').includes('GameManager.' + name));
                if (scope) {
                    const count = state.counts[scope] || 0;
                    state.counts[scope] = count + 1;
                    const ratio = scope === 'createEnemyPlane' ? [0.25, 0.01, 0.75, 0.01][count % 4]
                        : scope === 'createBulletProp' ? [0.5, 0.9][count % 2] : 0.9;
                    state.calls.push({frame: state.frame, ratio, scope});
                    return ratio;
                }
                if (/GameManager\./.test(lines[4] || '')) throw new Error('Unknown gameplay random caller');
            }
            if (/randomRangeInt/.test(lines[3] || '') && /GameManager.createEnemyPlane/.test(lines[4] || '')) {
                const ratio = [0.25, 0.5, 0.75, 0.5][state.calls.length % 4];
                state.calls.push({frame: state.frame, ratio});
                return ratio;
            }
        }
        return original();
    };
})();
