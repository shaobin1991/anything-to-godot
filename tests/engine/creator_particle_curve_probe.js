() => {
    const cc = window.portCC;
    if (!['3.3.2', '3.4.2'].includes(cc.VERSION)) throw new Error('Curve probe requires Creator 3.3.2 or 3.4.2');
    const range = window.portCurveRange;
    if (!range) throw new Error('Supply a particle CurveRange as window.portCurveRange');
    cc.director.pause();
    const cases = [];
    const times = [-0.1, 0, 0.0000005, 0.25, 0.5 - 0.000002, 0.5 - 0.0000005, 0.5, 0.5 + 0.0000005, 0.5 + 0.000002, 1 - 0.0000005, 1, 1.1];
    for (const interpolation of [0, 1, 2]) {
        for (const knots of [[0, 0.5, 1], [0, 0.5, 0.5000005, 1], [0, 0.0000005, 1]]) {
            const keys = knots.map((_, i) => ({value: [0.2, 0.8, -0.2, 0.6][i], interpolationMode: interpolation, leftTangent: 0.2, rightTangent: -0.75, tangentWeightMode: 0, easingMethod: 0}));
            range.mode = 1;
            range.multiplier = 1.25;
            range.spline.assignSorted(knots, keys);
            cases.push({name: `${interpolation}/${knots.join(',')}`, configuration: {mode: 1, multiplier: 1.25, spline: {_times: knots, _values: keys}}, samples: times.map(time => ({time, value: range.evaluate(time, 0.5)}))});
        }
    }
    return {engine: cc.VERSION, cases, scope: 'Clamped unweighted scalar curves: exact/near keys and dense keys; no native baked-curve or rendered-animation acceptance'};
}
