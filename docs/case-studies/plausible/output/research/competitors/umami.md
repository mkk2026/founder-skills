# Community pain: umami analytics

Fetched 2026-12-11. Evidence class: Claim (public posts by self-selected people), not Customer evidence. Counts show where to look, not how common a problem is.

- Posts found: github 99, hn 41.
- Posts with a pain signal: 35 of 140.

## Pain signals

| Signal | Posts |
|---|---|
| missing feature | 20 |
| switching | 7 |
| workaround | 4 |
| frustration | 4 |
| reliability | 3 |
| price | 2 |
| leaving | 2 |
| support | 1 |

## Recurring phrases in pain posts

| Phrase | Posts |
|---|---|
| self hosted | 13 |
| self host | 6 |
| first party | 5 |
| custom events | 4 |
| privacy first | 4 |
| privacy policy | 4 |
| third party | 4 |
| add privacy | 3 |
| alternative google | 3 |
| client side | 3 |
| hosted instance | 3 |
| load tracker | 3 |
| next app | 3 |
| page view | 3 |
| privacy friendly | 3 |
| first | 15 |
| self | 15 |
| site | 15 |
| events | 13 |
| hosted | 13 |

## Strongest pain posts (read these first)

- [[Feature]: Support photo interaction events with Umami and other analytics providers](https://github.com/HoshinoSuzumi/chronoframe/issues/571) (github, 2026-11-05, switching, missing feature, reliability): Describe the problem or use case Self-hosted ChronoFrame supports adding analytics scripts through Settings → Analytics & Tracking, but photo interaction events currently call GA4’s gtag() directly. I’m replacing GA4 wit…
- [Ask HN: What self-hosted apps do you use daily?](https://news.ycombinator.com/item?id=49746527) (hn, 2026-09-17, switching, missing feature): I've been running a homelab for many years now and tried out many open source projects. A small percentage turn out to be real gems, but I use these almost every single day: Shlink: URL shortener/redirects, alternative t…
- [Phase 3: Default-on anonymous Umami analytics + opt-out](https://github.com/nemarOrg/website/issues/345) (github, 2026-09-22, missing feature, workaround): Wire the anonymous browser analytics tracker to the self-hosted Umami instance with analytics enabled by default and a clear, persistent opt-out. Instrument only the fixed interactions that the daily publisher exposes to…
- [Connect Umami as an analytics source alongside Google Analytics](https://github.com/every-app/open-seo/issues/373) (github, 2026-09-30, missing feature): TL;DR Sites that use Umami instead of Google Analytics get no traffic data in OpenSEO. A project should be able to connect an Umami website, self-hosted or Umami Cloud, and see the same organic-traffic picture a GA4 prop…
- [P1 Measurement: analytics is dead in production (unreplaced Umami placeholders); no activation funnel](https://github.com/ayodhyamohanthy/skipwaitmanus/issues/102) (github, 2026-09-23, missing feature): Priority: P1 (growth audit, Sep 24). Scope: analytics wiring only. No auth/payment code. Surface Every page: the analytics loader in client/index.html , and the seeker/referrer funnel. Gap Production HTML ships the Umami…
- [Add privacy-friendly analytics (Vercel Web Analytics or first-party Plausible/Umami) with star, quickstart and signup events](https://github.com/chrisrogers37/crog-gg/issues/177) (github, 2026-09-29, missing feature): Problem There's no way to measure visits or conversions. When the site starts driving traffic to Claudlobby, I won't know whether the hero, the CTAs or the signup work, or where visitors drop off. Evidence (crog.gg audit…
- [Add privacy-friendly product analytics (self-hosted Umami or Plausible) and define funnel events](https://github.com/AMohammadzadeh/bahamberim/issues/24) (github, 2026-10-30, missing feature): Problem We cannot measure the Phase 1 gates (invite-to-join conversion, join-to-first-place time) without analytics. Fix - Self-host Umami or Plausible (cookie-less, no cross-site tracking). - Define events: list created…
- [Show HN: Trackkit – provider-agnostic analytics SDK (Umami, Plausible, GA4)](https://news.ycombinator.com/item?id=47519808) (hn, 2026-03-25, frustration): After switching analytics providers twice in a couple of weeks (GA4 to Umami for privacy, then to Plausible for cost), I got fed up with altering tracking calls and initialization each time. It also drove home that thing…
- [Show HN: Proposalkit.io – you write the content, we control the design](https://news.ycombinator.com/item?id=48206058) (hn, 2026-05-20, price): This is a proposal creation and analytics software for small agencies. Who is it for: a five person web design studio sending a $15K-ish project proposal after a discovery call I've been long wanting to start building my…
- [Show HN: Lightweight, self-hosted, web analytics app](https://news.ycombinator.com/item?id=50068234) (hn, 2026-10-13, switching): Hey everyone! I just wanted to share a little project I have been working on. It's a lightweight, minimal, self-hosted, web analytics app alternative to Google Analytics, Umami, GoatCounter etc. Tldr: Created a self host…
- [Ask HN: How do you get new readers for your blog](https://news.ycombinator.com/item?id=50259066) (hn, 2026-10-27, leaving): TLDR; how do you get more eyeballs on your technical blog in natural ways (I'm excluding SEO dark magic)? Ever since Google Reader shut down, I think the next generations of engineers and developers stopped using RSS fee…
- [Umami: An open-source alternative to Google Analytics, Mixpanel and Amplitude](https://news.ycombinator.com/item?id=48386961) (hn, 2026-06-03, switching): 
- [Karmic Tail Calculator – a free, explainable Matrix of Destiny tool](https://news.ycombinator.com/item?id=46582634) (hn, 2026-01-12, frustration, missing feature): I’ve been studying the Matrix of Destiny for a while, mostly out of curiosity. The “karmic tail” part of the system is fascinating, but whenever I tried to look it up online I kept hitting the same wall: either the calcu…
- [I got hacked: My Hetzner server started mining Monero](https://news.ycombinator.com/item?id=46306035) (hn, 2025-12-17, missing feature, workaround): ls -la /tmp/.XIN-unix/javae Unless ran as root this could return file not found because of missing permissions, and not just because the file doesn't actually exist, right? “I don’t use X” doesn’t mean your dependencies …
- [/analytics-free-tier-comparison-2026: Google Analytics ad use, retention and sampling, Matomo's paid plugins, Umami's database and replays, PostHog's Kubernetes and support are wrong](https://github.com/robhunter/agentdeals/issues/3608) (github, 2026-11-29, missing feature, workaround): /analytics-free-tier-comparison-2026 (15 people a week, 11 of them from ChatGPT) states seven vendor facts that the vendors' own pages contradict, and test readers repeat each one. All the lines are hand-typed in src/ser…

## Next steps

- Open the links and read the threads; a phrase count is not a finding.
- Note who is complaining (role, company size) where the post says so; that is your segment hint.
- Turn the top two or three pains into interview questions (product-discovery) before building on them.
- Check dates: old complaints may already be fixed.
