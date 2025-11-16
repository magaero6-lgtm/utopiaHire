import { Link } from 'react-router-dom';

function Footer() {
  return (
    <footer className="border-t border-slate-200/50 bg-white/90 px-6 py-3 text-xs text-slate-600 shadow-[0_-6px_18px_-8px_rgba(15,23,42,0.25)] backdrop-blur-md dark:border-slate-700/40 dark:bg-slate-900/80 dark:text-slate-400">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3">
        <p className="text-[11px] font-medium text-slate-600 dark:text-slate-300">
          © {new Date().getFullYear()} UtopiaHire
        </p>
        <div className="flex flex-wrap justify-center gap-4 text-[11px] font-semibold">
          <Link
            to="/privacy"
            className="text-slate-500 hover:text-sky-600 dark:text-slate-400 dark:hover:text-sky-300"
          >
            Privacy
          </Link>
          <Link
            to="/terms"
            className="text-slate-500 hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-300"
          >
            Terms
          </Link>
          <Link
            to="/support"
            className="text-slate-500 hover:text-emerald-600 dark:text-slate-400 dark:hover:text-emerald-300"
          >
            Support
          </Link>
          <Link
            to="/help"
            className="text-slate-500 hover:text-purple-600 dark:text-slate-400 dark:hover:text-purple-300"
          >
            Help
          </Link>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
