# Product hypothesis

Problem-first software discovery is the product hypothesis: buyers describe a need and inspect matching listings with disclosed evidence and limits. Developers can publish a reviewed product profile. Long-term optional aggregate demand analytics may help developers understand unmet needs, but raw searches remain private and are never sold.

The current MVP demonstrates a local synthetic workflow and lexical search. It does not establish that buyers want this product, that the ranking is high quality, or that listings represent real vendors. No payment, lead sale, sponsored ranking or external contact is implemented.

## Existing alternatives

Software catalogs, search engines, app marketplaces, review sites, technical communities and AI answer/search tools already help buyers discover products. Their information, freshness, trust signals and monetization differ; this MVP has not run a comparative product study. Problem-first lexical search is an interface hypothesis, not a proven unique capability.

This project should not claim it is “completely different” from competitors without measured comparisons. A defensible distinction might emerge from transparent capability/limitation fields, evidence provenance and privacy-preserving unmet-demand summaries. That needs buyer research and evaluation against existing directories, search and review workflows.

## Evidence and limits

Twenty fictional listings plus one clearly labeled AI Runtime Firewall mock-prototype listing are seeded. Synthetic documentation/evidence uses `example.test`. Search ranks token overlap with hand-authored synonyms and reports the method. The 22-query evaluation has 20 authored relevant labels and two no-match labels; its precision@5 and latency are in `search-evaluation.json`. These results measure code behavior on a tiny synthetic fixture only. They do not validate real buyer intent, product quality, vendor interest, demand or business viability.
