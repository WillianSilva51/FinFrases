import { createSubscriber, unsubscribeSubscriber } from "./client.js";


export const SubscriberService = {
    async createSubscriber(subscriber) {
        try {
            const data = await createSubscriber(subscriber);
            return data;
        } catch (error) {
            console.error("Error creating subscriber:", error);
            throw error;
        }
    },

    async unsubscribeSubscriber(unsubscribeToken) {
        try {
            await unsubscribeSubscriber(unsubscribeToken);
        } catch (error) {
            console.error("Error unsubscribing subscriber:", error);
            throw error;
        }
    }
}
