function SupportPage() {
  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="max-w-3xl space-y-4">
          <span className="chip">We're here to help</span>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white">
            Support Center
          </h1>
          <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300">
            Find answers to common questions or contact our team. We typically
            respond within one business day.
          </p>
        </div>
      </section>

      <div className="grid gap-8 lg:grid-cols-2">
        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Contact channels
          </h2>
          <ul className="space-y-3 text-sm text-slate-600 dark:text-slate-300">
            <li>
              <strong className="text-slate-700 dark:text-slate-100">
                Email:
              </strong>{' '}
              support@utopiahire.com
            </li>
            <li>
              <strong className="text-slate-700 dark:text-slate-100">
                Chat:
              </strong>{' '}
              Use the in-app messenger for real-time conversations, weekdays 9am
              – 5pm PT.
            </li>
            <li>
              <strong className="text-slate-700 dark:text-slate-100">
                Status:
              </strong>{' '}
              Visit status.utopiahire.com for live platform uptime updates.
            </li>
          </ul>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Quick answers
          </h2>
          <ul className="space-y-3 text-sm text-slate-600 dark:text-slate-300">
            <li>
              Resume files stay on your device unless you opt into cloud
              storage.
            </li>
            <li>
              Interview simulations are deterministic—repeat sessions to compare
              improved answers.
            </li>
            <li>
              Need a data export or deletion? Send a note and we will confirm
              completion within 30 days.
            </li>
          </ul>
        </section>

        <section className="glass-card p-8 space-y-4 lg:col-span-2">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Incident response
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            If you discover a security vulnerability, please email
            security@utopiahire.com with details. We operate a 24/7 on-call
            rotation to triage and remediate issues quickly.
          </p>
        </section>
      </div>
    </div>
  );
}

export default SupportPage;
