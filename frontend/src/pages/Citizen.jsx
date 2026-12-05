
export function Eligibility({ catalog, getToken }) {

  const [schemeId, setSchemeId] = useState('');

  const [income, setIncome] = useState('');

  const [land, setLand] = useState('');

  const [result, setResult] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState('');

  async function checkEligibility(e) {

    e.preventDefault();

    setError('');
    setResult(null);
    setLoading(true);

    try {

      const token = await getToken();

      if (!token) {
        setError(
          'Please sign in to check your eligibility.'
        );
        return;
      }

      const answers = {};

      if (schemeId === 'pm-usp-csss') {

        answers.family_income =
          income === '' ? null : income;
      }

      if (schemeId === 'pm-kisan') {

        answers.landholding_farmer_family =
          land === ''
            ? null
            : land === 'yes';
      }

      const data = await request(
        '/api/eligibility/' +
          encodeURIComponent(schemeId),
        {
          method: 'post',
          token,
          data: answers
        }
      );

      if (
        !data.success ||
        !data.eligibility
      ) {
        throw new Error('Invalid API response');
      }

      setResult(data);

    } catch (err) {

      setError(
        err.response?.status === 401
          ? 'Please sign in again.'
          : 'Eligibility check failed. Try again.'
      );

    } finally {

      setLoading(false);
    }
  }

  function resetResult() {

    setResult(null);
    setError('');
  }

  const labels = {
    criteria_matched:
      'Initial criteria matched',

    criteria_not_met:
      'Criteria not met',

    more_information_required:
      'More information required'
  };

  const officialUrl = safeUrl(
    result?.official_url
  );

  return (

    <>

      <PageTitle
        eyebrow="UNDERSTAND THE REQUIREMENTS"
        title="Eligibility checker"
        description="Check initial government scheme requirements using your citizen profile."
      />

      <Notice>
        Preliminary screening only.
        Government authorities determine
        final eligibility and approval.
        Use fictional information in this prototype.
      </Notice>

      <CatalogueStatus catalog={catalog} />

      {catalog.status === 'ready' && (

        <form
          className="panel"
          onSubmit={checkEligibility}
        >

          <h2>Select a government scheme</h2>

          <select
            aria-label="Government scheme"
            required
            disabled={loading}
            value={schemeId}
            onChange={e => {

              setSchemeId(e.target.value);

              setIncome('');
              setLand('');

              resetResult();
            }}
          >

            <option value="">
              Choose a scheme
            </option>

            {catalog.schemes.map(s => (

              <option
                key={s.id}
                value={s.id}
              >
                {s.name}
              </option>

            ))}

          </select>

          {schemeId === 'pm-usp-csss' && (

            <div className="section">

              <label htmlFor="family-income">
                Annual gross parental or
                family income in rupees
              </label>

              <input
                id="family-income"
                type="number"
                min="0"
                step="0.01"
                placeholder="e.g. 150000"
                disabled={loading}
                value={income}
                onChange={e => {
                  setIncome(e.target.value);
                  resetResult();
                }}
              />

            </div>

          )}

          {schemeId === 'pm-kisan' && (

            <div className="section">

              <label htmlFor="landholding">
                Do you belong to a
                landholding farmer family?
              </label>

              <select
                id="landholding"
                disabled={loading}
                value={land}
                onChange={e => {
                  setLand(e.target.value);
                  resetResult();
                }}
              >

                <option value="">
                  Not sure
                </option>

                <option value="yes">
                  Yes
                </option>

                <option value="no">
                  No
                </option>

              </select>

            </div>

          )}

          {schemeId === 'pm-vishwakarma' && (

            <p>
              Your age will be retrieved from
              your saved citizen profile.
              <Link to="/profile">
                {' '}Update profile
              </Link>
            </p>

          )}

          <button
            type="submit"
            className="button primary"
            disabled={!schemeId || loading}
          >

            {loading
              ? 'Checking eligibility...'
              : 'Check eligibility'}

            <ArrowRight size={17} />

          </button>

          {error && (

            <p className="error" role="alert">
              {error}
              {' '}
              <Link to="/sign-in">
                Sign in
              </Link>
            </p>

          )}

        </form>

      )}

      {result && (

        <section
          className="panel"
          aria-live="polite"
        >

          <p className="eyebrow">
            ELIGIBILITY SCREENING RESULT
          </p>

          <h2>{result.scheme_name}</h2>

          <h3>
            {labels[result.eligibility.status]}
          </h3>

          <div className="card-top">

            <span>
              Matched:
              {' '}
              {result.eligibility.passed_count}
            </span>

            <span>
              Failed:
              {' '}
              {result.eligibility.failed_count}
            </span>

            <span>
              Missing:
              {' '}
              {result.eligibility.missing_count}
            </span>

          </div>

          <h3>Matched conditions</h3>

          {result.eligibility.passed_rules.map(
            r => (
              <p key={r.field}>
                ✓ {r.description}
              </p>
            )
          )}

          <h3>Failed conditions</h3>

          {result.eligibility.failed_rules.map(
            r => (
              <p key={r.field}>
                {r.description}
              </p>
            )
          )}

          <h3>Missing information</h3>

          {result.eligibility.missing_rules.map(
            r => (
              <p key={r.field}>
                {r.description}
              </p>
            )
          )}

          <h3>Additional verification required</h3>

          <ul>

            {result.eligibility.manual_checks.map(
              item => (
                <li key={item}>{item}</li>
              )
            )}

          </ul>

          <Notice>
            {result.eligibility.disclaimer}
          </Notice>

          {officialUrl && (

            <a
              className="button primary"
              href={officialUrl}
              target="_blank"
              rel="noreferrer"
            >

              Official scheme information

              <ExternalLink size={16} />

            </a>

          )}

        </section>

      )}

    </>
  );
}
