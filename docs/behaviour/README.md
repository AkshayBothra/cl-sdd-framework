# Living behaviour docs

A behaviour doc describes how one feature area of the product behaves **today**. Specs describe changes and ADRs describe decisions; after many specs have touched an area, this is the one place that says what is currently true. Keep one file per area, `docs/behaviour/<area>.md`, where `<area>` is the **Feature area** field of the spec (Appendix B). Update it in the same change that records Gate 4 acceptance, so it describes accepted behaviour, not plans. `cl-sdd ci` warns when a pull request changes the deliverable for a spec with a feature area but leaves that area's behaviour doc untouched (framework Section 7.4).

## Template (one paragraph per behaviour, plus the list of specs)

```markdown
# <Area name>

<What this area does for its users, in plain language: the main behaviours, the rules
and limits that apply (numbers included), and what happens on error. Describe what is
true now; leave history to the specs.>

Established by: SPEC-###, SPEC-### (amended by AMD-SPEC-###-#)
Last updated: YYYY-MM-DD, at Gate 4 of SPEC-###
```
