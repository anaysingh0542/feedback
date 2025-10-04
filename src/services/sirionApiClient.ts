// src/services/sirionApiClient.ts
import axios from 'axios';
import { Tenant } from '@prisma/client';
import { SirionAuthResponse } from '../types/sirionApi';
import fs from 'fs';
import path from 'path';

class SirionApiClient {
  private async getAuthToken(tenant: Tenant): Promise<string> {
    const authUrl = `${tenant.apiBaseUrl}/oauth/client/token`;
    console.log(`Authenticating for tenant: ${tenant.name} at ${authUrl}`);

    try {
      const response = await axios.post<SirionAuthResponse>(authUrl, {
        oauthClientId: tenant.clientId,
        oauthClientSecret: tenant.clientSecret,
      }, { headers: { 'Content-Type': 'application/json' } });

      if (response.data?.data?.access_token) {
        console.log(`Successfully authenticated tenant: ${tenant.name}`);
        return response.data.data.access_token;
      } else {
        throw new Error('Auth response did not contain access_token');
      }
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      console.error(`Error authenticating tenant ${tenant.name}:`, message);
      throw new Error(`Could not authenticate tenant ${tenant.name}.`);
    }
  }

  public async fetchFeedbackFile(tenant: Tenant, feedbackType: 1 | 2): Promise<string> {
    const token = await this.getAuthToken(tenant);
    const feedbackUrl = `${tenant.apiBaseUrl}/editor/api/v2/feedback/download`;
    console.log(`Fetching feedback file (type ${feedbackType}) for tenant: ${tenant.name}`);
    try {
      const response = await axios.post<Buffer>(
        feedbackUrl,
        { feedbackType },
        {
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          responseType: 'arraybuffer',
        }
      );

      const tempDir = path.join(process.cwd(), 'temp');
      if (!fs.existsSync(tempDir)) {
        fs.mkdirSync(tempDir);
      }
      const filePath = path.join(tempDir, `feedback_${tenant.name}_type${feedbackType}.xlsx`);
      fs.writeFileSync(filePath, response.data);
      console.log(`Successfully saved feedback file to: ${filePath}`);
      return filePath;
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      console.error(`Error fetching feedback file (type ${feedbackType}) for ${tenant.name}:`, message);
      throw new Error(`Could not fetch feedback file for ${tenant.name}`);
    }
  }
}

export const sirionApiClient = new SirionApiClient();
