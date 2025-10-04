// src/types/sirionApi.ts
export interface SirionAuthResponse {
  data: {
    access_token: string;
    expiration: number;
  };
}

// We'll use the generic FeedbackRecord from Prisma for the response data
// as the user confirmed the structure is identical.
