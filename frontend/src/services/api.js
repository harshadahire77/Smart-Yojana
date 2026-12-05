
import axios from "axios";

export const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://localhost:8000",

  timeout: 15000,
});


// ==========================================
// GENERAL API REQUEST
// ==========================================

export async function request(
  path,
  { token, method = "get", data } = {}
) {
  const response = await api({
    url: path,
    method,
    data,

    headers: token
      ? { Authorization: `Bearer ${token}` }
      : {},
  });

  return response.data;
}


// ==========================================
// CITIZEN PROFILE FIELDS
// ==========================================

const fields = [
  "full_name",
  "age",
  "gender",
  "state",
  "district",
  "occupation",
  "education",
  "annual_income",
  "social_category",
  "disability_status",
  "preferred_language",
  "interest",
];


// ==========================================
// VALIDATE PROFILE PAYLOAD
// ==========================================

export function profilePayload(profile) {
  const payload = {};

  for (const field of fields) {
    const value = profile[field];

    payload[field] =
      typeof value === "string"
        ? value.trim() || null
        : value ?? null;
  }

  payload.preferred_language =
    payload.preferred_language || "en";

  // Validate age

  if (payload.age !== null) {
    const age = Number(payload.age);

    if (
      !Number.isInteger(age) ||
      age < 0 ||
      age > 120
    ) {
      throw new Error("Invalid age");
    }

    payload.age = age;
  }

  // Validate annual income

  if (payload.annual_income !== null) {
    const income = String(
      payload.annual_income
    );

    if (
      !/^\d{1,12}(\.\d{1,2})?$/.test(income)
    ) {
      throw new Error("Invalid annual income");
    }

    payload.annual_income = income;
  }

  return payload;
}


// ==========================================
// AUTHENTICATED PROFILE REQUEST
// ==========================================

async function authenticatedProfile(
  getToken,
  method,
  data
) {
  const token = await getToken();

  if (!token) {
    throw new Error("Sign in again");
  }

  const result = await request("/api/profile", {
    token,
    method,
    data,
  });

  if (!result?.success || !result.completion) {
    throw new Error("Unexpected profile response");
  }

  if (method === "put" && !result.profile) {
    throw new Error("Profile not saved");
  }

  return result;
}


// ==========================================
// GET CITIZEN PROFILE
// ==========================================

export const fetchProfile = (getToken) =>
  authenticatedProfile(getToken, "get");


// ==========================================
// SAVE CITIZEN PROFILE
// ==========================================

export const saveProfile = (getToken, profile) =>
  authenticatedProfile(
    getToken,
    "put",
    profilePayload(profile)
  );
