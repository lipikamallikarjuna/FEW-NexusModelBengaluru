# Security

**Reporting a problem.** If you find a security problem (for example a way to run code on visitors' browsers, an exposed secret, or personal data that should not be public), please do not open a public issue. Report it privately through GitHub: on the repository's **Security** tab, choose **Report a vulnerability**. If that option is not available, contact the maintainer through https://github.com/lipikamallikarjuna and say only that you have a security report.

You can expect an acknowledgement within a week. Please give reasonable time for a fix before disclosing it publicly.

**Supported version.** Only the current `main` branch, which is what the website runs, receives fixes.

**How the project keeps secrets out of the code.** The site is static. API keys that must stay private (`OPENAQ_KEY`, `HF_TOKEN`) live only in GitHub Actions secrets and are used by scheduled workflows, never in the website. The two keys visible in `site/js/config.js` (CARTO base map and TomTom traffic tiles) are browser keys that any map website must send with each request; they carry no access to anything else, and should be restricted to this website's address in the providers' dashboards so that others cannot use them up.
