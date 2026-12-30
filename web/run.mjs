// Compares the results of the modules in dist with the two files expected.txt:
// run.mjs node|chromium|firefox|webkit
import { readFileSync } from 'node:fs';

// This function also runs in the page of a browser.
const calculate = async ([digest, pendulum]) => {
    const start = async bytes => {
        const env = { system_sin: Math.sin, system_cos: Math.cos };
        const { instance } = await WebAssembly.instantiate(Uint8Array.from(bytes), { env });
        return instance.exports;
    };
    const { science_digest } = await start(digest);
    const { pendulum_advance } = await start(pendulum);
    const angles = system => Array.from({ length: 8 }, (_, turn) =>
        pendulum_advance(2, 2, 0, 0, (turn + 1) * 4000, system, 0));
    return {
        digests: Array.from({ length: 21 }, (_, which) =>
            BigInt.asUintN(64, science_digest(which, 200000n)).toString()),
        angles: angles(0),
        system: angles(1)
    };
};

const read = path => readFileSync(new URL(path, import.meta.url));
const lines = path => read(path).toString().trim().split('\n').map(line => line.split(' '));
const modules = ['digest', 'pendulum'].map(name => [...read(`dist/${name}.wasm`)]);
const where = process.argv[2] ?? 'node';
let result, version = process.version;
if (where === 'node') {
    result = await calculate(modules);
} else {
    const browser = await (await import('playwright'))[where].launch();
    const page = await browser.newPage();
    result = await page.evaluate(calculate, modules);
    version = browser.version();
    await browser.close();
}

const name = `${where} ${version} on ${process.platform} ${process.arch}`;
const digests = lines('../digest/expected.txt').map(line => line.at(-1));
const angles = lines('../pendulum/expected.txt').map(line => Number(line.at(-1)));
const same = digests.every((value, i) => value === result.digests[i]) &&
    angles.every((value, i) => value === result.angles[i]);
console.log(`${name}: ${same ? 'same results' : 'different results'}`);
console.log(`package 32000 ${result.angles[7]}`);
console.log(`system 32000 ${result.system[7]}`);
if (!same) {
    console.log(result);
    process.exitCode = 1;
}
