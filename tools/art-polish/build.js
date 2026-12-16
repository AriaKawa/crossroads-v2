// Validate by default. Write the art pass only on an explicit --write.
async function main() { await require('./houses')(); await require('./brushes')(); }
main().catch(e => { console.error(e); process.exitCode = 1; });
