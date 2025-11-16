import { Outlet } from 'react-router-dom';
import ErrorBoundary from '../components/ErrorBoundary';
import Footer from '../components/Footer';
import Header from '../components/Header';
import Sidebar from '../components/Sidebar';

function AppLayout() {
  return (
    <div className="relative h-screen overflow-hidden bg-slate-100 text-slate-900 transition-colors duration-500 dark:bg-slate-950 dark:text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_0%_0%,rgba(59,130,246,0.18),transparent_60%),radial-gradient(circle_at_100%_10%,rgba(99,102,241,0.18),transparent_65%),linear-gradient(180deg,rgba(255,255,255,0.55),rgba(148,163,184,0.2))] dark:bg-[radial-gradient(circle_at_0%_0%,rgba(96,165,250,0.28),transparent_60%),radial-gradient(circle_at_100%_10%,rgba(129,140,248,0.25),transparent_65%),linear-gradient(180deg,rgba(15,23,42,0.7),rgba(15,23,42,0.9))]" />
      <div className="relative flex h-full flex-col">
        <Header />
        <div className="flex flex-1 overflow-hidden">
          <Sidebar />
          <main className="relative flex-1 overflow-y-auto px-4 pb-10 pt-6 sm:px-8">
            <div className="mx-auto w-full max-w-7xl space-y-10">
              <ErrorBoundary>
                <Outlet />
              </ErrorBoundary>
            </div>
          </main>
        </div>
        <Footer />
      </div>
    </div>
  );
}

export default AppLayout;
