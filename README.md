# Trademark Trail

[Open Trademark Trail](https://coolcode.ca/trademarktrail/) to follow a Canadian trademark through the action history published by the Canadian Intellectual Property Office (CIPO). Search the reviewed collection by mark, application number, registration number or subject. You can send the same text to the national CIPO search or open any application number directly on CIPO.

<!-- coolcode:guide -->
The CoolCode search covers selected applications. Sort by filing date or narrow the results by Nice class, which groups goods and services. Choose Unlisted for records without a published class in this collection. Choose a suggested name such as Donair or CANADARM, or type any name and follow the national search link to run it at CIPO. Enter an application number for a direct official link. Compare the two COFFEE CRISP applications for ice cream. One was abandoned and the other registered. Try TIMBITS next to see how the goods differ between two filings. Each timeline links to the official register and dates the status observation.
The fee comparison uses the number of distinct Nice classes on a selected record. Compare the cost of one hypothetical application or renewal across payment years. Published rates cannot reveal what the owner paid.
<!-- /coolcode:guide -->

## Canadian trademark highlights

[Browse the highlights](https://coolcode.ca/trademarktrail/highlights/). Try BLUENOSE for fishing nets, rum and wine, or compare the two Hockey Night in Canada designs filed on April 8, 2024. Each story opens the individual timelines, the original CIPO records and a two-application comparison. The listed goods describe the filing. They cannot establish sales or a connection between applicants.

Edit `scripts/highlights.py` to add a comparison. Keep each published anchor stable, check the wording against the numbered register entries and use at least two distinct applications in the roster. The first two open side by side. The build derives status and dates from the refreshed register and checks every reference.

## Read the source record

The [numbered record directory](https://coolcode.ca/trademarktrail/records/) and every timeline work without JavaScript. JavaScript enables local search, filters, direct CIPO lookup and shareable two-application comparisons. Some names appear more than once with different application numbers. This is a curated collection, and the page links to the [national register search](https://ised-isde.canada.ca/cipo/trademark-search/srch?lang=eng).

The page distinguishes the observed CIPO status from dated actions. Class numbers appear where CIPO explicitly lists them alongside goods or services. Filing and registration dates use the first matching dated action, falling back to the biographical fields. If the two disagree, the timeline flags the discrepancy and shows both dates. Unlisted means neither provided the date. The chronology uses the action date column. Due dates, agents, personal addresses and artwork are excluded.

The directory status chart counts each selected application once. Choosing a status clears other search terms and filters the cards. Where the roster supplies a comparison partner, each card links directly to that pair. These shares describe only this collection.

Typing filters the saved cards in the browser. The page puts filters and selected numbers in the URL for sharing, so anyone with that link can see them. No match here only means no selected application matched those filters.

Following the national link opens CIPO’s own search with the text in its All field. CIPO handles the results, limits and search syntax. Topic and status filters stay on CoolCode. The separate number link opens a single CIPO application. If the national search format changes, use the blank search link and paste the text directly. To verify the handoff, search COFFEE CRISP in CIPO’s All field and compare the resulting URL with the link from this tool. CIPO currently encodes its JSON before adding it as the payload parameter. Keep the settings in `web/model.mjs` aligned with that form.

The site uses the shared CoolCode tool counter and [correction form](https://coolcode.ca/report/?tool=trademarktrail).

## Address privacy

The [address privacy guide](https://coolcode.ca/trademarktrail/address-privacy/) distinguishes the public database entry, the copies on the Trademarks Document Retrieval Service and the official file. It links to CIPO’s own instructions. Visitors can tick a checklist without entering an address or uploading a document. The checklist works without JavaScript and has no submission or storage code.

The two search forms explain that the page URL includes the query. A no-referrer policy keeps that URL out of the Referer header on subsequent requests. Sharing or reloading the URL still shares the query with the recipient or server.

## Expand or customize

Review the address guide in `scripts/address_privacy.py` against the linked practice notice and both languages of the Trademark E-Services release notes before changing the labels or review date. This editorial review is independent of the weekly register check. Follow the test, build and publication steps below.

The [fee calculator](https://coolcode.ca/trademarktrail/fees/) uses integer Canadian cents in data/fees.json. Add a payment year from the linked CIPO schedule and update the worked examples, titles and tests alongside the rates. The examples list selects names from the saved register. Other records with valid class counts link directly to their own scenario. Change the reviewed date and hash only after reviewing the rules. The hash covers the UTF-8 text of the main element after joining whitespace-separated words with one space, as in scripts/fees.py. Follow the refresh, test and publication steps below.

Weekly online collection compares the published text with the reviewed copy and stores a separate dated result in register.json. Changes or retrieval problems produce a review notice and preserve the dated rates. Local register replay skips the comparison. The calculator never assigns historical payments to an applicant.


The shortcuts in `scripts/build.py` under `find_form` appear only when a saved name matches. Add a term to `examples` there to suggest a different search. Comparison shortcuts come from the roster.

1. Add a seven-digit CIPO application number, a topic and a brief editorial scope note to `data/roster.json`. Preserve leading zeroes. Put the featured example first and optionally add a short question in its `intro` field. Its comparison opens by default. An optional `compare_with` names a different application already in the collection. For a verified issue, add a journal URL, publication date and page citation. Check any linked history or jurisdiction independently.
2. From a Python 3.12 environment, install `python3 -m pip install -r scripts/collector-requirements.txt` and run `python3 scripts/refresh.py`. It checks the fee schedule and requests the named public pages, validates the returned numbers, labels and action histories, and replaces the single published edition after the collection succeeds. There is no archive of superseded editions on the site.
3. Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v` and `python3 scripts/build.py`. The default build is offline and uses the saved edition. To run the browser QA, install `tests/browser-requirements.txt` and Playwright Chromium, then run `python3 tests/browser_smoke.py`. For a locally installed Chromium, set `CHROMIUM_PATH`. Open `dist/` using a local HTTP server.
4. Commit changed source, roster, edition and documentation. The main Pages workflow tests and deploys. Each profile has a permanent route using its application number. The result directory and profiles appear in the [native sitemap](https://coolcode.ca/trademarktrail/sitemap.xml).

## Refresh and corrections

The `refresh.yml` workflow checks CIPO Fridays at 10:41 UTC and supports manual runs. A failed source check retains the previous published check date and surfaces the workflow failure. `data/status.json` in the built site exposes the last complete check and number of records. CIPO may revise older action history. On notice of a correction, refresh the affected record promptly or withdraw its page until corrected. In a removal, update the roster, remove the old record from the edition, rebuild the directory and sitemap, and notify any downstream users. The hub's independent watchdog monitors the collector.

## Attribution

Contains data licensed by Her Majesty the Queen in right of Canada, as represented by the Minister of Industry, the minister responsible for the administration of the Canadian Intellectual Property Office. [Terms and conditions for use of the Canadian Intellectual Property Data](https://ised-isde.canada.ca/site/canadian-intellectual-property-office/en/terms-and-conditions-use-canadian-intellectual-property-data). Anyone reproducing the IP data must keep that attribution and cease using earlier records when CIPO publishes a modification notice. The separate editorial topic and scope notes help readers navigate the records.
