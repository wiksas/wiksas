// Draws assets/stats.svg from the GitHub API. Run every 3 hours by .github/workflows/stats.yml.
import { writeFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

const LOGIN = 'wiksas';
const CHART_DAYS = 90;
const RED = '#c40d12';
const GREY = '#a8a8a8';

async function graphql(query) {
    const response = await fetch('https://api.github.com/graphql', {
        method: 'POST',
        headers: { Authorization: `Bearer ${process.env.GITHUB_TOKEN}`, 'User-Agent': LOGIN },
        body: JSON.stringify({ query }),
    });
    const body = await response.json();
    if (!response.ok || body.errors) throw new Error(`GitHub API ${response.status}: ${JSON.stringify(body)}`);
    return body.data.user;
}

async function load(today) {
    const { createdAt } = await graphql(`{ user(login: "${LOGIN}") { createdAt } }`);
    const firstYear = Number(createdAt.slice(0, 4));
    const years = Array.from({ length: Number(today.slice(0, 4)) - firstYear + 1 }, (_, i) => firstYear + i);
    // The API returns at most one year of contributions per collection.
    const user = await graphql(`{ user(login: "${LOGIN}") {
        pullRequests { totalCount }
        repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) { totalCount }
        recent: contributionsCollection { totalCommitContributions }
        ${years.map((year) => `y${year}: contributionsCollection(from: "${year}-01-01T00:00:00Z", to: "${year}-12-31T23:59:59Z") {
            contributionCalendar { weeks { contributionDays { date contributionCount } } }
        }`).join('\n')}
    } }`);
    return {
        createdAt,
        commits: user.recent.totalCommitContributions,
        pullRequests: user.pullRequests.totalCount,
        repositories: user.repositories.totalCount,
        days: years.flatMap((year) => user[`y${year}`].contributionCalendar.weeks)
            .flatMap((week) => week.contributionDays)
            .map(({ date, contributionCount }) => ({ date, count: contributionCount })),
    };
}

export function streaks(days) {
    let run = { length: 0 };
    let longest = run;
    let current = run;
    days.forEach(({ date, count }, i) => {
        if (count > 0) {
            run = { length: run.length + 1, from: run.from ?? date, to: date };
            if (run.length >= longest.length) longest = run;
        } else if (i < days.length - 1) {
            // An empty last day does not break the streak: today is not over yet.
            run = { length: 0 };
        }
        current = run;
    });
    return { current, longest };
}

const format = (date, options) => new Date(date).toLocaleDateString('en-US', { timeZone: 'UTC', ...options });
const short = (date) => format(date, { month: 'short', day: 'numeric' });
const range = ({ length, from, to }) => (length === 0 ? '' : length === 1 ? short(from) : `${short(from)} to ${short(to)}`);
const number = (value) => value.toLocaleString('en-US');

// Ink blot from the project images. The seed is fixed, so the shape is the same every day.
function inkBlot(cx, cy, radius) {
    let seed = 24;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const at = (angle, r) => `${(cx + Math.cos(angle) * r).toFixed(1)} ${(cy + Math.sin(angle) * r).toFixed(1)}`;
    const edge = Array.from({ length: 220 }, (_, i) => at((i / 220) * 2 * Math.PI, radius + (random() - 0.5) * 9));
    const drops = Array.from({ length: 46 }, () => {
        const [x, y] = at(random() * 2 * Math.PI, radius + 8 + random() ** 2 * 34).split(' ');
        return `<circle cx="${x}" cy="${y}" r="${(1 + random() ** 3 * 4).toFixed(1)}"/>`;
    });
    return `<path d="M${edge.join('L')}Z"/>${drops.join('')}`;
}

export function render({ createdAt, commits, pullRequests, repositories, days: allDays }, today) {
    const days = allDays.filter(({ date }) => date <= today).sort((a, b) => a.date.localeCompare(b.date));
    const { current, longest } = streaks(days);
    const total = days.reduce((sum, { count }) => sum + count, 0);
    const activeDays = days.slice(-365).filter(({ count }) => count > 0).length;

    const chart = days.slice(-CHART_DAYS);
    const busiest = chart.reduce((a, b) => (b.count >= a.count ? b : a));
    const baseline = 730;
    const pitch = 1080 / CHART_DAYS;
    const bars = chart.map(({ count }, i) => {
        const height = count === 0 ? 3 : Math.max(8, (count / busiest.count) * 140);
        const fill = count === 0 ? '#3a3a3a' : i === chart.length - 1 ? RED : '#fff';
        return `<rect x="${(60 + i * pitch).toFixed(1)}" y="${(baseline - height).toFixed(1)}" width="8" height="${height.toFixed(1)}" fill="${fill}" style="animation-delay:${i * 4}ms"/>`;
    });
    const months = chart.map(({ date }, i) => (date.endsWith('-01')
        ? `<text x="${(60 + i * pitch).toFixed(1)}" y="768" class="note">${format(date, { month: 'short' })}</text>` : ''));

    const figures = [
        [commits, 'commits', 'last 12 months'],
        [activeDays, 'active days', 'last 12 months'],
        [pullRequests, 'pull requests', 'all time'],
        [repositories, 'repositories', 'public'],
    ].map(([value, label, note], i) => {
        const x = 195 + i * 270;
        return `<text x="${x}" y="862" class="mid" font-size="60" font-weight="700">${number(value)}</text>
<text x="${x}" y="902" class="mid label">${label}</text>
<text x="${x}" y="938" class="mid note">${note}</text>`;
    });

    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 980" width="1200" height="980" role="img" aria-labelledby="t">
<title id="t">${LOGIN} on GitHub: ${current.length} day streak, longest ${longest.length}, ${number(total)} contributions, ${number(commits)} commits in the last 12 months</title>
<style>
text { font-family: "Segoe UI", system-ui, -apple-system, Roboto, "Helvetica Neue", Arial, sans-serif; fill: #fff }
.mid { text-anchor: middle }
.end { text-anchor: end }
.label { font-size: 32px }
.note { font-size: 27px; fill: ${GREY} }
.ink { fill: ${RED}; transform-origin: 600px 285px; animation: ink 500ms cubic-bezier(0.23, 1, 0.32, 1) backwards }
.bars rect { transform-box: fill-box; transform-origin: bottom; animation: grow 500ms cubic-bezier(0.23, 1, 0.32, 1) backwards }
@keyframes ink { from { transform: scale(0.95); opacity: 0 } }
@keyframes grow { from { transform: scaleY(0) } }
@media (prefers-reduced-motion: reduce) { .ink, .bars rect { animation: none } }
</style>
<rect width="1200" height="980"/>
<text x="60" y="78" font-size="40" font-weight="700">${LOGIN}'s GitHub stats</text>
<text x="1140" y="78" class="end note">Updated ${format(today, { month: 'short', day: 'numeric', year: 'numeric' })}</text>
<g class="ink">${inkBlot(600, 285, 150)}</g>
<text x="600" y="312" class="mid" font-size="130" font-weight="700">${current.length}</text>
<text x="600" y="362" class="mid label">day streak</text>
<text x="600" y="500" class="mid note">${range(current)}</text>
<text x="220" y="285" class="mid" font-size="84" font-weight="700">${number(total)}</text>
<text x="220" y="335" class="mid label">contributions</text>
<text x="220" y="375" class="mid note">since ${format(createdAt, { month: 'short', year: 'numeric' })}</text>
<text x="980" y="285" class="mid" font-size="84" font-weight="700">${longest.length}</text>
<text x="980" y="335" class="mid label">longest streak</text>
<text x="980" y="375" class="mid note">${range(longest)}</text>
<text x="60" y="562" class="note">Contributions per day, last ${CHART_DAYS} days</text>
<text x="1140" y="562" class="end note">${busiest.count > 0 ? `Busiest: ${busiest.count} on ${short(busiest.date)}` : ''}</text>
<g class="bars">${bars.join('')}</g>
${months.join('')}
${figures.join('\n')}
</svg>
`;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
    const today = new Date().toISOString().slice(0, 10);
    await writeFile(new URL('../assets/stats.svg', import.meta.url), render(await load(today), today));
}
