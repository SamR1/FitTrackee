import type {
  ActionContext,
  CommitOptions,
  DispatchOptions,
  Store as VuexStore,
} from 'vuex'

import { AUTH_USER_STORE } from '@/store/constants'
import type { IRootState } from '@/store/modules/root/types'
import type { IPagePayload, IPagination } from '@/types/api'
import type {
  TMessagePreferencesPayload,
  TNotificationPreferences,
} from '@/types/notifications.ts'
import type {
  IAuthUserProfile,
  IFollowRequestsActionPayload,
  ILoginOrRegisterData,
  IUserDeletionPayload,
  IUserEmailPayload,
  IUserPasswordResetPayload,
  IUserPayload,
  IUserPicturePayload,
  IUserPreferencesPayload,
  IUserSportPreferencesResetPayload,
  IUserProfile,
  IUserSportPreferencesPayload,
  IUserAccountPayload,
  IUserAccountUpdatePayload,
  IExportRequest,
  IUserReportAction,
  IUserAppealPayload,
  IGetUserProfilePayload,
  IArchiveUploadTask,
} from '@/types/user'

export interface IAuthUserState {
  isAuthenticated: boolean
  authUserProfile: IAuthUserProfile
  isAccountConfirmationSuccess: boolean
  isRegistrationSuccess: boolean
  isSuccess: boolean
  loading: boolean
  exportRequest: IExportRequest | null
  followRequests: IUserProfile[]
  blockedUsers: IUserProfile[]
  userReportAction: IUserReportAction
  timezones: string[]
  archiveUploadTasks: {
    task: IArchiveUploadTask
    tasks: IArchiveUploadTask[]
    loading: boolean
    pagination: IPagination
  }
}

export interface IAuthUserActions {
  [AUTH_USER_STORE.ACTIONS.CHECK_AUTH_USER](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.CONFIRM_ACCOUNT](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserAccountUpdatePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.CONFIRM_EMAIL](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserAccountUpdatePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_USER_PROFILE](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IGetUserProfilePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_ACCOUNT_SUSPENSION](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_FOLLOW_REQUESTS](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IPagePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.LOGIN_OR_REGISTER](
    context: ActionContext<IAuthUserState, IRootState>,
    data: ILoginOrRegisterData
  ): void

  [AUTH_USER_STORE.ACTIONS.LOGOUT](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_PROFILE](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_FOLLOW_REQUESTS](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IFollowRequestsActionPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_ACCOUNT](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserAccountPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_PREFERENCES](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserPreferencesPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_SPORT_PREFERENCES](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserSportPreferencesPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_PICTURE](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserPicturePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.SEND_PASSWORD_RESET_REQUEST](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserEmailPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.RESEND_ACCOUNT_CONFIRMATION_EMAIL](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserEmailPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.RESET_USER_PASSWORD](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserPasswordResetPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.RESET_USER_SPORT_PREFERENCES](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserSportPreferencesResetPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.DELETE_ACCOUNT](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserDeletionPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.DELETE_PICTURE](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.ACCEPT_PRIVACY_POLICY](
    context: ActionContext<IAuthUserState, IRootState>,
    acceptedPolicy: boolean
  ): void

  [AUTH_USER_STORE.ACTIONS.REQUEST_DATA_EXPORT](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_REQUEST_DATA_EXPORT](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_BLOCKED_USERS](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IPagePayload
  ): void

  [AUTH_USER_STORE.ACTIONS.APPEAL](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: IUserAppealPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_USER_SANCTION](
    context: ActionContext<IAuthUserState, IRootState>,
    actionId: string
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_NOTIFICATIONS_PREFERENCES](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: TNotificationPreferences
  ): void

  [AUTH_USER_STORE.ACTIONS.UPDATE_USER_MESSAGE_PREFERENCES](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: TMessagePreferencesPayload
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_TIMEZONES](
    context: ActionContext<IAuthUserState, IRootState>
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_ARCHIVE_UPLOAD_TASK](
    context: ActionContext<IAuthUserState, IRootState>,
    taskId: string
  ): void

  [AUTH_USER_STORE.ACTIONS.GET_ARCHIVE_UPLOAD_TASKS](
    context: ActionContext<IAuthUserState, IRootState>,
    payload: { page?: number }
  ): void

  [AUTH_USER_STORE.ACTIONS.DELETE_ARCHIVE_UPLOAD_TASK](
    context: ActionContext<IAuthUserState, IRootState>,
    taskId: string
  ): void

  [AUTH_USER_STORE.ACTIONS.ABORT_ARCHIVE_UPLOAD_TASK](
    context: ActionContext<IAuthUserState, IRootState>,
    taskId: string
  ): void
}

export interface IAuthUserGetters {
  [AUTH_USER_STORE.GETTERS.ARCHIVE_UPLOAD_TASK](
    state: IAuthUserState
  ): IArchiveUploadTask

  [AUTH_USER_STORE.GETTERS.ARCHIVE_UPLOAD_TASKS](
    state: IAuthUserState
  ): IArchiveUploadTask[]

  [AUTH_USER_STORE.GETTERS.ARCHIVE_UPLOAD_TASKS_LOADING](
    state: IAuthUserState
  ): boolean

  [AUTH_USER_STORE.GETTERS.ARCHIVE_UPLOAD_TASKS_PAGINATION](
    state: IAuthUserState
  ): IPagination

  [AUTH_USER_STORE.GETTERS.AUTH_USER_PROFILE](
    state: IAuthUserState
  ): IAuthUserProfile

  [AUTH_USER_STORE.GETTERS.BLOCKED_USERS](state: IAuthUserState): IUserProfile[]

  [AUTH_USER_STORE.GETTERS.EXPORT_REQUEST](
    state: IAuthUserState
  ): IExportRequest | null

  [AUTH_USER_STORE.GETTERS.FOLLOW_REQUESTS](
    state: IAuthUserState
  ): IUserProfile[]

  [AUTH_USER_STORE.GETTERS.HAS_ADMIN_RIGHTS](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.HAS_MODERATOR_RIGHTS](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.HAS_OWNER_RIGHTS](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.IS_AUTHENTICATED](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.IS_ACCOUNT_CONFIRMATION_SUCCESS](
    state: IAuthUserState
  ): boolean

  [AUTH_USER_STORE.GETTERS.IS_PROFILE_NOT_LOADED](
    state: IAuthUserState
  ): boolean

  [AUTH_USER_STORE.GETTERS.IS_REGISTRATION_SUCCESS](
    state: IAuthUserState
  ): boolean

  [AUTH_USER_STORE.GETTERS.IS_SUCCESS](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.IS_SUSPENDED](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.IS_PROFILE_LOADED](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.USER_LOADING](state: IAuthUserState): boolean

  [AUTH_USER_STORE.GETTERS.ACCOUNT_SUSPENSION](
    state: IAuthUserState
  ): IUserReportAction

  [AUTH_USER_STORE.GETTERS.USER_SANCTION](
    state: IAuthUserState
  ): IUserReportAction

  [AUTH_USER_STORE.GETTERS.TIMEZONES](state: IAuthUserState): string[]
}

export type TAuthUserMutations<S = IAuthUserState> = {
  [AUTH_USER_STORE.MUTATIONS.SET_EXPORT_REQUEST](
    state: S,
    exportRequest: IExportRequest | null
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_IS_AUTHENTICATED](
    state: S,
    isAuthenticated: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_AUTH_USER_PROFILE](
    state: S,
    authUserProfile: IAuthUserProfile
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_BLOCKED_USERS](
    state: S,
    blockedUsers: IUserProfile[]
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_FOLLOW_REQUESTS](
    state: S,
    followRequests: IUserProfile[]
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_IS_SUCCESS](
    state: S,
    isSuccess: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_USER_LOADING](
    state: S,
    loading: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_IS_REGISTRATION_SUCCESS](
    state: S,
    isAccountConfirmationSuccess: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.UPDATE_IS_ACCOUNT_CONFIRMATION_SUCCESS](
    state: S,
    isRegistrationSuccess: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_ACCOUNT_SUSPENSION](
    state: S,
    accountSuspension: IUserReportAction
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_USER_SANCTION](
    state: S,
    sanction: IUserReportAction
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_TIMEZONES](state: S, timezones: string[]): void
  [AUTH_USER_STORE.MUTATIONS.SET_ARCHIVE_UPLOAD_TASK](
    state: S,
    task: IArchiveUploadTask
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_ARCHIVE_UPLOAD_TASKS](
    state: S,
    tasks: IArchiveUploadTask[]
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_ARCHIVE_UPLOAD_TASKS_LOADING](
    state: S,
    loading: boolean
  ): void
  [AUTH_USER_STORE.MUTATIONS.SET_ARCHIVE_UPLOAD_TASKS_PAGINATION](
    state: S,
    pagination: IPagination
  ): void
}

export type TAuthUserStoreModule<S = IAuthUserState> = Omit<
  VuexStore<S>,
  'commit' | 'getters' | 'dispatch'
> & {
  dispatch<K extends keyof IAuthUserActions>(
    key: K,
    payload?: Parameters<IAuthUserActions[K]>[1],
    options?: DispatchOptions
  ): ReturnType<IAuthUserActions[K]>
} & {
  getters: {
    [K in keyof IAuthUserGetters]: ReturnType<IAuthUserGetters[K]>
  }
} & {
  commit<
    K extends keyof TAuthUserMutations,
    P extends Parameters<TAuthUserMutations[K]>[1],
  >(
    key: K,
    payload?: P,
    options?: CommitOptions
  ): ReturnType<TAuthUserMutations[K]>
}
