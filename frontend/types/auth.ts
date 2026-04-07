export interface AuthUser {
  id: string;
  name: string;
  age: number;
  email: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export interface RegisterRequest {
  name: string;
  age: number;
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}
