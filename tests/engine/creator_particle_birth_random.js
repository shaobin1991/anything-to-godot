(() => {
    const original = Math.random.bind(Math);
    window.portBirthRandom = {active:false, tape:[], draws:[], index:0};
    Math.random = () => {
        const state = window.portBirthRandom;
        if (!state.active) return original();
        if (state.scope === 'particle' && !/(ParticleSystem|ShapeModule|TextureAnimationModule)\./.test(new Error().stack)) return original();
        const value = state.tape[state.index++ % state.tape.length];
        state.draws.push(value);
        return value;
    };
})();
