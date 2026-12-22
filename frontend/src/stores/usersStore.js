import api from "../api/axios.js"
import { defineStore } from "pinia";
import { ref } from "vue";


export const useUsersStore = defineStore("useUsersStore", () => {
    const loading = ref(false)
    const error = ref(null)

    async function fetchUserInfo(userId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get(`/users/${userId}`)
            const data = response.data

            return data
        } catch (exc) {
            const detail = exc.response?.data?.detail;

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n");
            } else if (typeof detail === "string") {
                error.value = detail;
            } else {
                error.value = "Something went wrong.";
            }

            throw exc;
        } finally {
            loading.value = false
        }
    }

    async function fetchUserListings(limit, skip, status = null) {
        loading.value = true
        error.value = null

        try {
            const params = {
                limit,
                skip,
                ...(status ? { status } : {})
            }

            const response = await api.get("/users/account/listings", {
                params
            })

            return response.data

        } catch (exc) {
            const detail = exc.response?.data?.detail

            if (Array.isArray(detail)) {
                error.value = detail.map(err => err.msg).join("\n")
            } else if (typeof detail === "string") {
                error.value = detail
            } else {
                error.value = "Something went wrong."
            }

            throw exc

        } finally {
            loading.value = false
        }
    }

    return {
        loading,
        error,
        fetchUserInfo,
        fetchUserListings,
    } 
})