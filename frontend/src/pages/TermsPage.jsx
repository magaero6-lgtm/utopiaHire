function TermsPage() {
  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="max-w-3xl space-y-4">
          <span className="chip">Usage guidelines</span>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white">
            Terms of Service
          </h1>
          <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300">
            These terms describe the commitments between you and UtopiaHire. By
            accessing the platform, you agree to follow the practices set out
            below so that everyone can benefit from a safe and fair experience.
          </p>
        </div>
      </section>

      <div className="space-y-8">
        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Acceptable use
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Use the platform only for lawful purposes and in line with
            employment-search activities. Automated scraping, reverse
            engineering, or exploiting loopholes is prohibited.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Account responsibilities
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            You are responsible for safeguarding access credentials and for the
            content you upload. Notify us immediately if you suspect
            unauthorized use of your account.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Service updates
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Features evolve to keep improving the experience. We may modify or
            discontinue parts of the service with reasonable notice. Continued
            use signifies acceptance of updated terms.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Liability
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            We strive for accurate insights, but hiring decisions ultimately
            rest with employers. UtopiaHire is not responsible for outcomes that
            occur beyond the scope of the services provided.
          </p>
        </section>
      </div>
    </div>
  );
}

export default TermsPage;
