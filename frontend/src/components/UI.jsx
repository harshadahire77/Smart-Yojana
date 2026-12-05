
import React from "react";
import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  ArrowRight,
  Bookmark,
  CheckCircle2,
  CircleHelp,
  Info,
  GraduationCap,
  Sprout,
  HeartPulse,
  BriefcaseBusiness,
  House,
  Users,
  HandHeart,
  Store,
  Accessibility,
  Compass,
} from "lucide-react";
import { motion } from "framer-motion";


// Category Icons

const icons = {
  GraduationCap,
  Sprout,
  HeartPulse,
  BriefcaseBusiness,
  House,
  Users,
  HandHeart,
  Store,
  Accessibility,
};

export function CategoryIcon({ name, ...props }) {
  const Icon = icons[name] || Compass;
  return <Icon {...props} />;
}


// Smart Yojana Brand Logo

export function Brand() {
  return (
    <Link
      to="/"
      className="brand"
      aria-label="Smart Yojana home"
    >
      <img
        src="/favicon.png"
        alt=""
        className="smart-yojana-logo"
        width={44}
        height={44}
        style={{
          objectFit: "contain",
          flexShrink: 0,
        }}
      />

      <span className="brand-word">
        Smart
        <span className="brandaccent"> Yojana</span>

        <small>PUBLIC BENEFITS, SIMPLIFIED</small>
      </span>
    </Link>
  );
}


// Scroll Reveal Animation

export function Reveal({ children, className = "" }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 8 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.15 }}
      transition={{ duration: 0.32 }}
    >
      {children}
    </motion.div>
  );
}


// Reusable Page Heading

export function PageTitle({
  eyebrow,
  title,
  description,
  action,
}) {
  return (
    <div className="page-title">
      <div>
        <p className="eyebrow">{eyebrow}</p>

        <h1>{title}</h1>

        <p className="muted">{description}</p>
      </div>

      {action}
    </div>
  );
}


// Government Scheme Card

export function SchemeCard({
  scheme,
  saved,
  onSave,
}) {
  return (
    <article className="scheme-card">
      <div className="card-top">

        <span className="tag">
          {scheme.category}
        </span>

        {onSave && (
          <button
            className="icon-btn"
            aria-label={
              saved ? "Remove bookmark" : "Save scheme"
            }
            aria-pressed={saved}
            onClick={() => onSave(scheme.id)}
          >
            <Bookmark
              size={19}
              fill={saved ? "currentColor" : "none"}
            />
          </button>
        )}
      </div>

      <small className="muted">
        {scheme.scope} • Sample record
      </small>

      <h3>{scheme.name}</h3>

      <p>{scheme.description}</p>

      <div className="card-bottom">

        <span className="sample-label">
          Illustrative only
        </span>

        <Link
          className="text-link"
          to={`/schemes/${scheme.id}`}
        >
          View details
          <ArrowUpRight size={15} />
        </Link>

      </div>
    </article>
  );
}


// Information Notice

export function Notice({ children }) {
  return (
    <div className="notice">
      <Info size={19} />
      <span>{children}</span>
    </div>
  );
}


// Empty State Component

export function Empty({
  title = "Nothing to show yet",
  children,
}) {
  return (
    <div className="empty">

      <CircleHelp size={30} />

      <h3>{title}</h3>

      <p>{children}</p>

      <Link
        className="button secondary"
        to="/schemes"
      >
        Explore schemes
        <ArrowRight size={16} />
      </Link>

    </div>
  );
}


// Eligibility Status Component

export function Status({ value }) {
  return (
    <span
      className={`status ${
        value === true
          ? "yes"
          : value === false
          ? "no"
          : "unknown"
      }`}
    >

      {value === true ? (
        <CheckCircle2 size={16} />
      ) : (
        <CircleHelp size={16} />
      )}

      {value === true
        ? "Matches demo rule"
        : value === false
        ? "Does not match"
        : "More information needed"}

    </span>
  );
}
