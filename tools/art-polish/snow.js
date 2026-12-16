const { svg, paste, flip } = require('./kit');
// Hand-traced snow caps. Each line follows the edge of one roof, away from
// plants, vents, signage, chimneys, the water tank and turbine blades.
const roofs = {
    ct: {
        market: ['M48 18L63 6L78 18', 'M39 47L65 31L84 44', 'M10 80L44 62', 'M91 42L126 63', 'M35 84H65 M90 78L97 71L108 79 M118 74L127 68L140 78'],
        market_N: ['M76 18L91 6L105 18', 'M109 41L115 46 M32 62L76 36', 'M106 63L144 82', 'M14 78L31 68L45 79 M55 78L69 68L80 77'],
        market_E: ['M26 12H58', 'M25 42H46 M52 42H58', 'M62 60L96 77', 'M34 75L48 66L63 76']
    },
    ft: {
        cottage: ['M17 14Q26 5 35 6H75Q85 7 90 14'], cottage_N: ['M17 14Q26 5 35 6H75Q85 7 90 14'], cottage_E: ['M14 18Q22 6 37 6H52Q63 6 71 16'],
        cottage2: ['M15 65Q24 45 43 46H57 M76 46H95Q113 46 120 61'], cottage2_E: ['M13 66Q23 47 39 47 M63 47Q77 47 86 63'], cottage2_N: ['M14 65Q24 45 43 46H57 M76 46H95Q113 46 120 61'],
        cottage3: ['M15 58L25 49H88L105 52 M37 36Q60 9 87 31'], cottage3_E: ['M12 59L26 46H40 M47 46H63 M15 38L30 25'], cottage3_N: ['M11 60Q14 51 23 50H88 M39 34Q60 10 83 30'],
        market: ['M16 19Q22 7 34 7H113Q131 6 140 23'], market_N: ['M16 19Q22 7 34 7H113Q131 6 140 23'], market_E: ['M15 30Q45 -11 80 29'],
        farm: ['M22 20Q34 6 49 6H115Q136 7 140 22'], farm_E: ['M27 17Q53 -5 85 16'], farm_N: ['M22 20Q34 6 49 6H115Q136 7 140 22'],
        farm2: ['M21 39Q34 24 51 24H119Q133 24 146 36 M152 25H184'], farm2_E: ['M35 37Q51 9 82 34 M93 26H121'], farm2_N: ['M56 38Q71 24 88 24H150Q168 24 179 40 M10 25H43'],
        farm3: ['M61 57Q78 20 117 39Q134 46 141 61 M154 40L199 40 M51 75H143'], farm3_E: ['M32 74Q63 29 93 72 M97 42H140 M17 91Q24 77 32 74'], farm3_N: ['M71 56Q89 11 133 25Q152 32 160 58 M8 32L57 32 M66 71H166'],
        cookhouse: ['M60 29H116Q132 30 143 42'], cookhouse_E: ['M12 55Q16 38 35 32 M63 32Q77 39 81 55'], cookhouse_N: ['M19 41Q28 29 43 29H97'],
        lumber3: ['M19 46L29 41H105 M119 42H151 M59 32Q78 6 103 26'], lumber3_E: ['M23 46L31 42H56 M68 43L77 50'], lumber3_N: ['M58 41H140 M81 31Q105 2 135 31'],
        hunter3: ['M60 37Q84 1 125 31 M67 54H139'], hunter3_E: ['M14 69Q20 55 37 51 M54 50L73 51 M52 29Q61 28 70 34'], hunter3_N: ['M72 35Q101 2 135 34 M56 53H126']
    }
};
module.exports = async function snow(st, sheet) {
    for (let [key, lines] of Object.entries(roofs[st])) {
        let f = sheet.get(key, 'Winter');
        let layers = lines.map((line) => {
            const w = st === 'ct' ? 2.7 : 3.5;
            return '<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="' + line + '" transform="translate(0 1.7)" stroke="#52658a" stroke-width="' + (w + 1.5) + '"/><path d="' + line + '" transform="translate(0 1)" stroke="#acc6e6" stroke-width="' + (w + 1) + '"/><path d="' + line + '" stroke="#f1f9ff" stroke-width="' + w + '"/><path d="' + line + '" stroke="white" stroke-width="' + (w + .8) + '" stroke-dasharray="4 3 9 4 15 2"/></g>';
        }).join('');
        const cap = await svg(f.width, f.height, layers);
        // Clip to the roof silhouette so a pixel of snow never floats outside the cabin.
        for (let k of key.endsWith('_E') ? [key, key.replace('_E', '_W')] : [key]) {
            let base = sheet.get(k, 'Winter');
            let ink = k === key ? cap : flip(cap);
            for (let i = 3; i < ink.data.length; i += 4)
                if (base.data[i] < 220)
                    ink.data[i] = 0;
            paste(base, ink, 0, 0);
            sheet.set(k, 'Winter', base);
        }
    }
};
