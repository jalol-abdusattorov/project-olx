import api from "../api/axios.js"
import { defineStore } from "pinia"
import { computed, ref } from "vue"


export const useListingsStore = defineStore('useListingsStore', () => {
    const loading = ref(false)
    const error = ref(null)

    async function fetchListings(subcategoryId, filters, limit, skip) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/listings", {
                params: {
                    subcategory_id: subcategoryId,
                    filters: JSON.stringify(filters),
                    limit: limit,
                    skip: skip
                }
            })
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

    async function fetchListingsGC(global_category, filters, limit, skip) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get('/listings/global_category/all', {
                params: {
                    global_category,
                    filters: JSON.stringify(filters),
                    limit,
                    skip
                }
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

    async function createListing(formData) {
        loading.value = true
        error.value = null

        try {
            const response = await api.post('/listings', formData)
            const data = response.data

            return data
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

    async function listingDetails(listingId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get(`/listings/${listingId}`)
            const data = response.data

            return data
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

    async function enableListing(listingId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.put(`/listings/enable-listing/${listingId}`)
            const data = response.data

            return data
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
    async function disableListing(listingId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.put(`/listings/disable-listing/${listingId}`)
            const data = response.data

            return data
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
    async function extendListing(listingId, extendingDays) {
        loading.value = true
        error.value = null

        try {
            const response = await api.put(`/listings/extend-listing/${listingId}`, null, { params: { extending_days: extendingDays } })
            const data = response.data

            return data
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
    async function deleteListing(listingId) {
        loading.value = true
        error.value = null

        try {
            const response = await api.delete(`/listings/${listingId}`)
            const data = response.data

            return data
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

    async function buyListing(listingId, credentials) {
        loading.value = true
        error.value = null

        try {
            const response = await api.post(`/listing/buy/${listingId}`, credentials)
            const data = response.data

            return data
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

    async function searchListings(search) {
        loading.value = true
        error.value = null

        try {
            const response = await api.get("/listings/search/search-by-title", { params: { search: search } })
            const data = response.data

            return data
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
        fetchListings,
        fetchListingsGC,
        createListing,
        listingDetails,

        enableListing,
        disableListing,
        extendListing,
        deleteListing,

        buyListing,
        searchListings,
    }
})