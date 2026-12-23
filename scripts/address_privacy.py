"""Editorial guide based on CIPO's public notice and the two E-Services release notes."""

CIPO = 'https://ised-isde.canada.ca/site/canadian-intellectual-property-office/en/'
NOTICE = (CIPO + 'trademarks/practice-notices/requests-redact-postal-addresses-or-remove-'
          'unrelated-documents-personal-information-trademarks')
RELEASES = CIPO + 'trademarks/trademark-online-services-release-notes'
FRENCH = ('https://ised-isde.canada.ca/site/office-propriete-intellectuelle-canada/fr/'
          'marques-commerce/services-ligne-marques-commerce-notes-mise-jour')
CONTACT = CIPO + 'contact-canadian-intellectual-property-office'


def privacy_page():
    title = 'Can I hide my home address on a Canadian trademark?'
    desc = ('See which copies CIPO can redact, what stays public and how to prepare an '
            'address redaction request without entering personal details here.')
    body = f'''<article class="address-guide">
<h1>{title}</h1>
<p class="lead">In exceptional cases, the Canadian Intellectual Property Office (CIPO) can mask a home address on specific online documents. A postal address must still appear in the public database.</p>

<div class="filing-example">
<h2>Suppose you moved your business out of your home</h2>
<p>Your public listing now shows your office address. Your original application still shows your home address. What would an approved redaction change?</p>
<dl>
<dt>Online document</dt><dd>CIPO replaces each approved copy on the Trademarks Document Retrieval Service (TDRS) with a copy that masks the old address.</dd>
<dt>Public listing</dt><dd>The Canadian Trademarks Database still shows your name and office address. The file history adds “Redaction recorded”.</dd>
<dt>Official original</dt><dd>The original stays intact. Anyone who orders a copy of the original filing can still see the old address.</dd>
</dl>
</div>

<aside class="filing-warning" aria-labelledby="before-sending">
<h2 id="before-sending">Before you send anything online</h2>
<p>CIPO says a correctly filed request stays off the TDRS whether CIPO accepts or denies it. Using General Correspondence incorrectly can <strong>automatically publish your request</strong> on the TDRS.</p>
<p>Check the request type in Trademark E-Services. CIPO lists these names in its English and French release notes.</p>
<ul>
<li><a href="{RELEASES}">Request to redact or remove documents</a></li>
<li lang="fr"><a href="{FRENCH}" hreflang="fr">Demande de caviardage ou de retrait de documents</a></li>
</ul>
<p>If you’re unsure which option to use, <a href="{CONTACT}">ask CIPO</a> before entering sensitive details. The <a href="{NOTICE}">practice notice</a> also gives mailing and fax instructions.</p>
</aside>

<section aria-labelledby="prepare">
<h2 id="prepare">Prepare an address redaction request</h2>
<p>The applicant, registered owner or appointed trademark agent can make a request for free. Prepare a separate request for each application or registration.</p>
<p>Gather these details privately. Tick the boxes as you go. This checklist sends nothing to CIPO and asks for no personal details.</p>
<ul class="prepare-list">
<li><label><input type="checkbox" autocomplete="off">The applicant’s or registered owner’s name and the application or registration number, if known</label></li>
<li><label><input type="checkbox" autocomplete="off">The address you want masked</label></li>
<li><label><input type="checkbox" autocomplete="off">Each document showing that address and its filing date</label></li>
<li><label><input type="checkbox" autocomplete="off">The specific privacy or security concern in your circumstances</label></li>
<li><label><input type="checkbox" autocomplete="off">A replacement postal address if the one you want masked is still the current public address</label></li>
</ul>
<p><a class="primary" href="{NOTICE}">Read CIPO’s full filing instructions</a></p>
<details><summary>What if an unrelated document was filed by mistake?</summary>
<p>CIPO has a separate process for an unrelated document that contains personal information and was filed in error. Identify the applicant or owner, the file number if known, each document and its filing date. Explain what personal information it contains, why the document is unrelated and how the error happened. If approved, CIPO removes it from both the TDRS and the official file.</p></details>
<p class="small">CIPO excludes Madrid System designations from this notice and considers Protocol applications and registrations individually. Separate rules apply to evidence and confidentiality orders under section 45.1.</p>
<p class="small">Reviewed December 23, 2026 against CIPO’s <a href="{NOTICE}">September 10 practice notice</a> and <a href="{RELEASES}">Trademark E-Services release notes</a>.</p>
</section>
</article>'''
    return title, desc, body
