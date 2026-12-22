# Sample run: Pipeline

*Recorded 2026-12-22 with `google:gemini-3.1-flash-lite` · 3 steps · 1,388 tokens · $0.0013 · 4.4 s.*
*Model output varies between runs. Regenerate with `uv run python scripts/record_example.py pipeline`.*

## Input

> Why unit tests are worth writing

## Steps

### 1. `pipeline.outline`
*189 tokens · $0.0002*

**Prompt**
> Topic: Why unit tests are worth writing

**Output**
```json
{
  "points": [
    "Unit tests provide immediate feedback that helps identify and fix bugs early in the development cycle.",
    "A robust suite of tests serves as reliable documentation, explaining how individual components of the system are intended to function.",
    "Writing tests encourages modular, loosely coupled code, which makes the overall architecture easier to maintain and refactor.",
    "Automated testing provides the confidence necessary to make frequent changes and deploy new features without breaking existing functionality."
  ]
}
```

### 2. `pipeline.draft`
*520 tokens · $0.0006*

**Prompt**
> Outline:
> 1. Unit tests provide immediate feedback that helps identify and fix bugs early in the development cycle.
> 2. A robust suite of tests serves as reliable documentation, explaining how individual components of the system are intended to function.
> 3. Writing tests encourages modular, loosely coupled code, which makes the overall architecture easier to maintain and refactor.
> 4. Automated testing provides the confidence necessary to make frequent changes and deploy new features without breaki …

**Output**
```json
{
  "text": "Unit testing is a fundamental practice in modern software development, offering numerous benefits that extend far beyond mere error checking. By integrating testing into the development workflow, teams can build more resilient and maintainable systems.\n\nFirst, unit tests provide immediate feedback that helps identify and fix bugs early in the development cycle. By verifying individual functions and components in isolation, developers can catch errors the moment they are introduced, rather than discovering them during complex integration phases or after the software has been deployed to production. This \"fail-fast\" approach significantly reduces the time and cost associated with debugging.\n\nSecond, a robust suite of tests serves as reliable documentation, explaining how individual components of the system are intended to function. Unlike technical manuals that can quickly become outdated, unit tests are living documents that reflect the actual behavior of the code. New team members can examine these tests to understand the expected inputs, outputs, and edge cases of a module, making onboarding and knowledge sharing much more efficient.\n\nThird, writing tests encourages modular, loosely coupled code, which makes the overall architecture easier to maintain and refactor. To make code testable, developers are naturally pushed to break complex logic into smaller, discrete units with clear responsibilities. This focus on modularity reduces dependencies between different parts of the system, resulting in a cleaner architecture that is significantly easier to update or modify as requirements evolve.\n\nFinally, automated testing provides the confidence necessary to make frequent changes and deploy new features without breaking existing functionality. With a comprehensive safety net of tests, developers can refactor legacy code or add new capabilities knowing that if a regression occurs, the test suite will immediately flag the issue. This creates a stable environment that fosters innovation and enables teams to ship software with greater speed and reliability."
}
```

### 3. `pipeline.polish`
*679 tokens · $0.0005*

**Prompt**
> Draft:
> Unit testing is a fundamental practice in modern software development, offering numerous benefits that extend far beyond mere error checking. By integrating testing into the development workflow, teams can build more resilient and maintainable systems.
>
> First, unit tests provide immediate feedback that helps identify and fix bugs early in the development cycle. By verifying individual functions and components in isolation, developers can catch errors the moment they are introduced, rather …

**Output**
```json
{
  "result": "Unit testing is a cornerstone of modern software development, offering benefits that extend well beyond bug detection. Integrating testing into the development workflow helps teams build more resilient, maintainable systems.\n\nFirst, unit tests provide immediate feedback, allowing developers to identify and fix errors early. By verifying components in isolation, teams can catch bugs during development rather than during complex integration or after deployment. This \"fail-fast\" approach significantly reduces debugging time and costs.\n\nSecond, a robust test suite acts as reliable, up-to-date documentation. Unlike manuals that quickly become obsolete, unit tests reflect the code's actual behavior. They help new team members understand inputs, outputs, and edge cases, making onboarding and knowledge sharing more efficient.\n\nThird, writing tests encourages modular, loosely coupled code. To make code testable, developers naturally break complex logic into smaller, discrete units with clear responsibilities. This focus on modularity reduces dependencies, resulting in a cleaner architecture that is easier to update as requirements evolve.\n\nFinally, automated testing provides the confidence needed to deploy frequent updates. A comprehensive safety net allows developers to refactor legacy code or add features knowing the test suite will flag any regressions. This stability fosters innovation and enables teams to ship software faster and more reliably."
}
```

## Result

`run_pipeline(...).output`

```json
{
  "result": "Unit testing is a cornerstone of modern software development, offering benefits that extend well beyond bug detection. Integrating testing into the development workflow helps teams build more resilient, maintainable systems.\n\nFirst, unit tests provide immediate feedback, allowing developers to identify and fix errors early. By verifying components in isolation, teams can catch bugs during development rather than during complex integration or after deployment. This \"fail-fast\" approach significantly reduces debugging time and costs.\n\nSecond, a robust test suite acts as reliable, up-to-date documentation. Unlike manuals that quickly become obsolete, unit tests reflect the code's actual behavior. They help new team members understand inputs, outputs, and edge cases, making onboarding and knowledge sharing more efficient.\n\nThird, writing tests encourages modular, loosely coupled code. To make code testable, developers naturally break complex logic into smaller, discrete units with clear responsibilities. This focus on modularity reduces dependencies, resulting in a cleaner architecture that is easier to update as requirements evolve.\n\nFinally, automated testing provides the confidence needed to deploy frequent updates. A comprehensive safety net allows developers to refactor legacy code or add features knowing the test suite will flag any regressions. This stability fosters innovation and enables teams to ship software faster and more reliably.",
  "outline": [
    "Unit tests provide immediate feedback that helps identify and fix bugs early in the development cycle.",
    "A robust suite of tests serves as reliable documentation, explaining how individual components of the system are intended to function.",
    "Writing tests encourages modular, loosely coupled code, which makes the overall architecture easier to maintain and refactor.",
    "Automated testing provides the confidence necessary to make frequent changes and deploy new features without breaking existing functionality."
  ]
}
```
