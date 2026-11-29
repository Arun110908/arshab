import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import ThemeToggle from "./ThemeToggle";
import ArshaChat from "./ArshaChat";

const items = [
  { to: "/", label: "Dashboard", icon: "🏠", end: true },
  { to: "/learn", label: "Learning Hub", icon: "📚" },
  { to: "/quizzes", label: "Quizzes", icon: "🧩" },
  { to: "/projects", label: "Projects", icon: "🚀" },
  { to: "/playground", label: "Code Playground", icon: "💻" },
];

export default function Layout() {
  const [open, setOpen] = useState(false);
  return (
    <div className="app-shell min-h-screen lg:flex">
      <aside className={`${open ? "block" : "hidden"} sidebar border-b p-4 lg:block lg:w-64 lg:border-b-0 lg:border-r`}>
        <NavLink to="/" className="brand flex items-center gap-3 mb-8" onClick={() => setOpen(false)}>
          <span className="brand-mark">✦</span>
          <span><strong>ARSHAB</strong><small className="block">Your AI learning universe</small></span>
        </NavLink>
        <p className="nav-caption">YOUR WORKSPACE</p>
        <nav className="space-y-2" aria-label="Main">
          {items.map(item => (
            <NavLink key={item.to} to={item.to} end={item.end}
              onClick={() => setOpen(false)}
              className={({isActive}) => `nav-item ${isActive ? "nav-active" : ""}`}>
              <span className="nav-icon">{item.icon}</span><span>{item.label}</span>
              {item.to === "/" && <span className="nav-dot" />}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-note mt-10">
          <span className="text-2xl">🌱</span>
          <strong>Small steps. Big dreams.</strong>
          <p>Every line of code takes you closer to becoming an AI Engineer.</p>
        </div>
        <div className="sidebar-footer">Made with curiosity <span>♥</span></div>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="topbar flex items-center justify-between px-4 py-3 sm:px-7">
          <button className="menu-button lg:hidden" onClick={() => setOpen(!open)} aria-label="Toggle menu">☰</button>
          <div className="topbar-label">LEARN · BUILD · CREATE</div>
          <ThemeToggle />
        </header>
        <main className="main-content mx-auto max-w-6xl p-4 sm:p-7 lg:p-9"><Outlet /></main>
      </div>
      <ArshaChat />
    </div>
  );
}
