class EdxTemplate:
    """Supported by the default Open edX theme."""

    grade_result = """
<div class="test">
  <header>Test results</header>
  <section>
    <div class="shortform">
      {summary}
    </div>
    <div class="longform">
      {errors}
      {tests}
    </div>
  </section>
</div>
    """

    test_case_correct = """
<div class="result-output result-correct">
  <h4>{short-description}</h4>
  <pre>{long-description}</pre>
  <dl>
    <dt>Output:</dt>
    <dd class="result-actual-output">
      <pre>{actual-output}</pre>
    </dd>
  </dl>
</div>
    """

    test_case_incorrect = """
<div class="result-output result-incorrect">
  <h4>{short-description}</h4>
  <pre>{long-description}</pre>
  <dl>
    <dt>Your output:</dt>
    <dd class="result-actual-output">
      <pre>{actual-output}</pre>
    </dd>
    <dt>Correct output:</dt>
    <dd>
      <pre>{expected-output}</pre>
    </dd>
  </dl>
</div>
    """

    errors = """
<div class="result-errors">
  <ul>
    {error-list}
  </ul>
</div>
    """

    individual_error = """
<li><pre>{}</pre></li>
    """
