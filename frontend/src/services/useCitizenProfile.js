
import {
  useEffect,
  useRef,
  useState,
} from "react";

import {
  fetchProfile,
  saveProfile,
} from "./api";


// ==========================================
// INITIAL PROFILE COMPLETION
// ==========================================

const emptyCompletion = {
  percentage: 0,
  completed_fields: 0,
  total_fields: 5,
};

const required = [
  "age",
  "state",
  "occupation",
  "education",
  "annual_income",
];


// ==========================================
// DEMO PROFILE COMPLETION
// ==========================================

function demoCompletion(profile) {
  const count = required.filter(
    (key) =>
      profile[key] !== null &&
      profile[key] !== undefined &&
      String(profile[key]).trim() !== ""
  ).length;

  return {
    percentage: count * 20,
    completed_fields: count,
    total_fields: 5,
  };
}


// ==========================================
// CITIZEN PROFILE HOOK
// ==========================================

export function useCitizenProfile(auth) {
  const [demo, setDemo] = useState({});

  const [remote, setRemote] = useState({
    profile: {},
    completion: emptyCompletion,
    status: "loading",
  });

  const [revision, setRevision] = useState(0);

  const tokenRef = useRef(auth.getToken);

  useEffect(() => {
    tokenRef.current = auth.getToken;
  }, [auth.getToken]);


  // Load profile after successful sign-in

  useEffect(() => {
    if (
      !auth.enabled ||
      !auth.ready ||
      !auth.signedIn
    ) {
      return;
    }

    let active = true;

    setRemote({
      profile: {},
      completion: emptyCompletion,
      status: "loading",
    });

    fetchProfile(() => tokenRef.current())

      .then((result) => {
        if (active) {
          setRemote({
            profile: result.profile || {},
            completion: result.completion,
            status: "ready",
          });
        }
      })

      .catch(() => {
        if (active) {
          setRemote({
            profile: {},
            completion: emptyCompletion,
            status: "error",
          });
        }
      });

    return () => {
      active = false;
    };

  }, [
    auth.enabled,
    auth.ready,
    auth.signedIn,
    auth.userId,
    revision,
  ]);


  // Retry failed profile request

  const retryProfile = () => {
    setRemote({
      profile: {},
      completion: emptyCompletion,
      status: "loading",
    });

    setRevision((value) => value + 1);
  };


  // Save profile to Supabase

  async function setProfile(next) {
    if (!auth.enabled) {
      setDemo(next);
      return;
    }

    if (
      !auth.signedIn ||
      remote.status !== "ready"
    ) {
      throw new Error("Profile unavailable");
    }

    const result = await saveProfile(
      () => tokenRef.current(),
      next
    );

    setRemote({
      profile: result.profile,
      completion: result.completion,
      status: "ready",
    });
  }


  // Select authenticated or demo profile

  const current = !auth.enabled

    ? {
        profile: demo,
        completion: demoCompletion(demo),
        status: "ready",
      }

    : auth.signedIn && auth.ready

    ? remote

    : {
        profile: {},
        completion: emptyCompletion,
        status: auth.ready
          ? "ready"
          : "loading",
      };


  // Return profile state and actions

  return {
    profile: current.profile,

    completion: current.completion,

    profileStatus: current.status,

    setProfile,

    retryProfile,

    cloudProfile: !!auth.enabled,

    clearDemoProfile: () => setDemo({}),
  };
}
