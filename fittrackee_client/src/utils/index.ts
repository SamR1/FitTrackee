import { AxiosError } from 'axios'
import type { ActionContext } from 'vuex'

import {
  AUTH_USER_STORE,
  EQUIPMENTS_STORE,
  ROOT_STORE,
  SPORTS_STORE,
} from '@/store/constants'
import type { IAuthUserState } from '@/store/modules/authUser/types'
import type { IEquipmentTypesState } from '@/store/modules/equipments/types'
import type { INotificationsState } from '@/store/modules/notifications/types'
import type { IOAuth2State } from '@/store/modules/oauth2/types'
import type { IReportsState } from '@/store/modules/reports/types'
import type { IRootState } from '@/store/modules/root/types'
import type { ISportsState } from '@/store/modules/sports/types'
import type { IStatisticsState } from '@/store/modules/statistics/types'
import type { ITileProvidersState } from '@/store/modules/tileProviders/types.ts'
import type { IUsersState } from '@/store/modules/users/types'
import type { IWorkoutsState } from '@/store/modules/workouts/types'
import type { IApiErrorMessage } from '@/types/api'
import type { IImagePixelsSizeError } from '@/types/api'
import type {
  IEquipment,
  IEquipmentError,
  IMiscEquipmentError,
} from '@/types/equipments'
import type { ISport } from '@/types/sports.ts'
import { removeCookies } from '@/utils/cookies.ts'

export const handleError = (
  context:
    | ActionContext<IRootState, IRootState>
    | ActionContext<IAuthUserState, IRootState>
    | ActionContext<IEquipmentTypesState, IRootState>
    | ActionContext<INotificationsState, IRootState>
    | ActionContext<IReportsState, IRootState>
    | ActionContext<IOAuth2State, IRootState>
    | ActionContext<IStatisticsState, IRootState>
    | ActionContext<ISportsState, IRootState>
    | ActionContext<ITileProvidersState, IRootState>
    | ActionContext<IUsersState, IRootState>
    | ActionContext<IWorkoutsState, IRootState>,
  error: AxiosError | null,
  msg = 'UNKNOWN'
): void => {
  // if request is canceled, no error to display
  if (error?.message === 'canceled') {
    return
  }

  const errorInfo: IApiErrorMessage | null = error?.response?.data
    ? error.response.data
    : null

  // if token is blacklisted, disconnect user
  if (
    error?.response?.status === 401 &&
    (errorInfo?.message === 'provide a valid auth token' ||
      errorInfo?.error === 'invalid_token')
  ) {
    removeCookies()
    context.dispatch(AUTH_USER_STORE.ACTIONS.CHECK_AUTH_USER)
    return
  }

  if (
    error?.response?.status === 400 &&
    errorInfo &&
    'errored_workouts' in errorInfo &&
    'new_workouts' in errorInfo
  ) {
    context.commit(ROOT_STORE.MUTATIONS.SET_ERROR_MESSAGES, {
      createdWorkouts: errorInfo.new_workouts,
      erroredWorkouts: errorInfo.errored_workouts,
    })
    return
  }

  const equipmentError = getEquipmentError(error, context)
  if (equipmentError) {
    context.commit(ROOT_STORE.MUTATIONS.SET_ERROR_MESSAGES, equipmentError)
    return
  }
  const miscEquipmentError = getMiscEquipmentError(error, context)
  if (miscEquipmentError) {
    context.commit(ROOT_STORE.MUTATIONS.SET_ERROR_MESSAGES, miscEquipmentError)
    return
  }
  const imagePixelsSizeError = getImagePixelsSizeError(error)
  if (imagePixelsSizeError) {
    context.commit(
      ROOT_STORE.MUTATIONS.SET_ERROR_MESSAGES,
      imagePixelsSizeError
    )
    return
  }

  const errorMessages = !error
    ? msg
    : error.response
      ? error.response.status === 413
        ? 'file size is greater than the allowed size'
        : errorInfo?.message
          ? errorInfo.message
          : msg
      : error.message
        ? error.message
        : msg

  context.commit(
    ROOT_STORE.MUTATIONS.SET_ERROR_MESSAGES,
    errorMessages.includes('\n')
      ? errorMessages
          .split('\n')
          .filter((m: string) => m !== '')
          .map((m: string) => `api.ERROR.${m}`)
      : `api.ERROR.${errorMessages}`
  )
}

const getEquipmentError = (
  error: AxiosError | null,
  context:
    | ActionContext<IRootState, IRootState>
    | ActionContext<IAuthUserState, IRootState>
    | ActionContext<IEquipmentTypesState, IRootState>
    | ActionContext<INotificationsState, IRootState>
    | ActionContext<IReportsState, IRootState>
    | ActionContext<IOAuth2State, IRootState>
    | ActionContext<IStatisticsState, IRootState>
    | ActionContext<ISportsState, IRootState>
    | ActionContext<ITileProvidersState, IRootState>
    | ActionContext<IUsersState, IRootState>
    | ActionContext<IWorkoutsState, IRootState>
) => {
  if (error?.response?.data) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    const data: IEquipmentError = { ...error.response.data }
    if ('equipment_id' in data) {
      const equipments: IEquipment[] = context.getters[
        EQUIPMENTS_STORE.GETTERS.EQUIPMENTS
      ].filter((equipment: IEquipment) => equipment.id === data.equipment_id)
      return {
        equipmentId: data.equipment_id,
        equipmentLabel: equipments.length === 0 ? null : equipments[0].label,
        status: data.status,
      }
    }
  }
  return null
}

const getMiscEquipmentError = (
  error: AxiosError | null,
  context:
    | ActionContext<IRootState, IRootState>
    | ActionContext<IAuthUserState, IRootState>
    | ActionContext<IEquipmentTypesState, IRootState>
    | ActionContext<INotificationsState, IRootState>
    | ActionContext<IReportsState, IRootState>
    | ActionContext<IOAuth2State, IRootState>
    | ActionContext<IStatisticsState, IRootState>
    | ActionContext<ISportsState, IRootState>
    | ActionContext<ITileProvidersState, IRootState>
    | ActionContext<IUsersState, IRootState>
    | ActionContext<IWorkoutsState, IRootState>
): IMiscEquipmentError | null => {
  if (error?.response?.data) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    const data: { sport_ids: number[]; message: string } = {
      ...error.response.data,
    }
    if ('sport_ids' in data) {
      const sportLabels: string[] = context.getters[SPORTS_STORE.GETTERS.SPORTS]
        .filter((sport: ISport) => data.sport_ids.includes(sport.id))
        .map((sport: ISport) => sport.label)
      return {
        sportLabels: sportLabels,
        message: data.message,
      }
    }
  }
  return null
}

const getImagePixelsSizeError = (
  error: AxiosError | null
): IImagePixelsSizeError | null => {
  if (error?.response?.data) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    const data: { file_pixels: number; max_pixels: number } = {
      ...error.response.data,
    }
    if (data.file_pixels && data.max_pixels) {
      return {
        file_pixels: data.file_pixels.toLocaleString(),
        max_pixels: data.max_pixels.toLocaleString(),
        message: 'IMAGE_PIXELS_SIZE_ERROR',
      }
    }
  }
  return null
}

export const getDarkTheme = (darkMode: boolean | null) => {
  if (
    darkMode === null &&
    window.matchMedia('(prefers-color-scheme: dark)').matches
  ) {
    return true
  }
  return darkMode === true
}
