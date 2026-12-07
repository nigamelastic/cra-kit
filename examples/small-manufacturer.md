This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

# Fictional example: a small manufacturer

This walkthrough uses an invented company and invented answers. No real company, person or product data appears here. The names and answers are made up to show how cra-kit works.

## 1. The fictional entity

Fenlight Devices is a fictional two-person team. It makes a connected plant-watering sensor called the Leaf Logger. The sensor runs software and sends readings to a phone app. Fenlight sells it in several EU countries under the name "Fenlight Leaf Logger". Fenlight is not a real company, and the Leaf Logger is not a real product.

## 2. The local answers

Each question takes a yes, a no or a blank. A blank means the answer is unknown. Fenlight answered as follows.

| Question | Answer |
| --- | --- |
| Does the product have digital elements? | Yes |
| Is the product placed on the EU market? | Yes |
| Do you develop it or have it developed? | Yes |
| Is it sold under your own name or trademark? | No |
| Do you substantially modify it? | No |
| Is it supplied only for non-commercial purposes? | No |

These answers stay on Fenlight's own machine. The tool does not send them anywhere.

## 3. The result is one of three outcomes

The questionnaire can return three results:

- **likely in scope**
- **likely out of scope**
- **needs more information**

Fenlight's answers lead to **likely in scope**, with the role **manufacturer**. The result also carries reasons and source keys.

```yaml
scope: likely_in_scope
role: manufacturer
summary: Likely in scope. You develop the product, or have it developed, and place it on the EU market.
reasons:
  - You develop the product, or have it developed, and place it on the EU market.
  - This points to the manufacturer role. Check the official text.
sources:
  - cra-eli-2024-2847
  - cra-summary
```

This is scope guidance, not a verdict. The word "likely" is not a legal decision. The tool does not say that Fenlight follows the rules. It does not promise certification. If one answer were blank, the tool would return **needs more information** instead of guessing. A non-commercial answer would show conditions to check in the official text.

## 4. The generated checklist

The generator keeps items that match the role and the scope result. Fenlight gets the eight manufacturer items. Items for other roles do not appear. Every generated file starts with the disclaimer.

```markdown
This is guidance, not legal advice. Verify with official sources and, if needed, a qualified professional.

# Checklist — manufacturer

- [ ] mfr-risk-assessment-01 — Assess security risks before you sell
  Find the security risks in your product. A risk is something that could let an attacker harm users.
  Write a short risk list and keep it with your project notes.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-tech-documentation-01 — Keep technical documentation
  Keep papers that explain your product and how you dealt with security risks.
  Put your design notes, risk list and test notes in one folder.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] vuln-handling-01 — Have a vulnerability handling process
  Plan how you will receive, assess and fix security problems after release.
  Write who receives a report, how you sort it and how you fix it.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-security-updates-01 — Say how long you will send security fixes
  Say how long you will send security fixes (the support period) and how users get them.
  Write the support period in your user notes and publish each fix.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-conformity-assessment-01 — Check the conformity assessment route
  A conformity assessment checks your product against the CRA's basic security rules. Check which route applies.
  Read the official text on assessment routes and record the one you use.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-user-instructions-01 — Give users clear instructions
  Give users clear instructions for safe use and for getting security fixes.
  Write a short 'use this product safely' guide and ship it with the product.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-incident-reporting-01 — Know the incident reporting rules
  Some security incidents must be reported. The official text sets the conditions.
  Read the official reporting rules and note what to watch and who to contact.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng

- [ ] mfr-declaration-ce-01 — Prepare the declaration and CE marking
  Write an EU declaration of conformity (a short statement that you followed the rules). Add CE marking (the mark on a product that shows it follows EU rules).
  Keep a signed copy with your evidence and check the mark on the product.
  Source: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
```

Fenlight also gets a local `status.json` with one row per item, plus the vulnerability and incident templates. Each unfinished item starts as `todo`. Fenlight can mark items as done and link each one to a file in the evidence log.

## 5. What the example does not say

The result is not a legal opinion about Fenlight. The tool cannot check the real product or the real market. Fenlight must read the official text and verify current status there. Fenlight can ask a qualified professional if a rule is unclear.

## Sources used in this example

- Official regulation text: https://eur-lex.europa.eu/eli/reg/2024/2847/oj/eng
- Plain-language EUR-Lex overview: https://eur-lex.europa.eu/EN/legal-content/summary/horizontal-cybersecurity-requirements-for-products-with-digital-elements-cyber-resilience-act.html

Both links appear in `content/sources.md`. They are official EU pages. Verify current status in the official text.
