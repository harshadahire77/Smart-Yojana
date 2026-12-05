
import React from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { ClerkProvider } from "@clerk/react";
import { Toaster } from "react-hot-toast";

import App from "./App";
import "./styles.css";
import "./civic.css";
import "./i18n";

const key = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY;

// Smart Yojana Authentication Design
const clerkAppearance = {
  variables: {
    colorPrimary: "#24584C",
    colorPrimaryForeground: "#FFFFFF",
    colorForeground: "#183C36",
    colorMutedForeground: "#596761",
    colorBackground: "#FFFFFF",
    colorInput: "#FAFAF8",
    colorInputForeground: "#1E302D",
    colorBorder: "#D8DCD3",
    colorRing: "#24584C",
    colorDanger: "#B42318",
    colorSuccess: "#247A50",

    fontFamily: "'DM Sans', sans-serif",
    fontFamilyButtons: "'DM Sans', sans-serif",
    fontSize: "15px",
    borderRadius: "8px",
  },

  options: {
    logoImageUrl: "/favicon.png",
    logoLinkUrl: "/",
    logoPlacement: "inside",
    socialButtonsPlacement: "top",
    socialButtonsVariant: "blockButton",
    showOptionalFields: false,
    privacyPageUrl: "/privacy",
    termsPageUrl: "/terms",
    helpPageUrl: "/help",
  },

  elements: {
    cardBox: "sy-auth-card-box",
    card: "sy-auth-card",
    headerTitle: "sy-auth-title",
    headerSubtitle: "sy-auth-subtitle",
    logoImage: "sy-auth-logo",
    socialButtonsBlockButton: "sy-auth-social",
    formFieldInput: "sy-auth-input",
    formFieldLabel: "sy-auth-label",
    formButtonPrimary: "sy-auth-primary",
    footerActionLink: "sy-auth-link",
    footer: "sy-auth-footer",
    dividerLine: "sy-auth-divider",
  },
};

// Custom authentication text
const clerkLocalization = {
  signIn: {
    start: {
      title: "Welcome back.",
      subtitle: "Your next opportunity is waiting.",
      actionText: "New to Smart Yojana?",
      actionLink: "Create an account",
    },
  },

  signUp: {
    start: {
      title: "Your journey starts here.",
      subtitle: "Discover public benefits made for you.",
      actionText: "Already have an account?",
      actionLink: "Sign in",
    },
  },
};

const content = (
  <BrowserRouter>
    <App clerkEnabled={Boolean(key)} />

    <Toaster
      position="bottom-right"
      toastOptions={{
        duration: 3000,
        style: {
          background: "#183C36",
          color: "#FFFFFF",
          borderRadius: "8px",
          fontFamily: "'DM Sans', sans-serif",
        },
      }}
    />
  </BrowserRouter>
);

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    {key ? (
      <ClerkProvider
        publishableKey={key}
        signInUrl="/sign-in"
        signUpUrl="/sign-up"
        signInFallbackRedirectUrl="/dashboard"
        signUpFallbackRedirectUrl="/dashboard"
        afterSignOutUrl="/"
        appearance={clerkAppearance}
        localization={clerkLocalization}
      >
        {content}
      </ClerkProvider>
    ) : (
      content
    )}
  </React.StrictMode>
);
