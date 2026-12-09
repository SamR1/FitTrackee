<template>
  <div class="workout-detail">
    <Modal
      v-if="displayModal === 'deleteWorkout'"
      :title="$t('common.CONFIRMATION')"
      :message="$t('workouts.WORKOUT_DELETION_CONFIRMATION')"
      @confirmAction="deleteWorkout(workoutObject.workoutId)"
      @cancelAction="hideModal()"
      @keydown.esc="hideModal()"
    />
    <WorkoutElevationModal
      v-if="workoutObject && displayModal === 'updateElevation'"
      :workout-object="workoutObject"
      :loading="workoutData.elevationLoading"
      @confirmAction="updateWorkoutElevationData"
      @cancelAction="hideModal()"
      @keydown.esc="hideModal()"
    />
    <Card>
      <template #title>
        <WorkoutCardTitle
          v-if="sport"
          :sport="sport"
          :workoutObject="workoutObject"
          :isWorkoutOwner="isWorkoutOwner"
          :refreshLoading="workoutData.refreshLoading"
          @displayModal="updateDisplayModal"
        />
        <ReportForm
          v-if="workoutData.currentReporting"
          :object-id="workoutObject.workoutId"
          object-type="workout"
        />
        <div
          class="report-submitted"
          v-if="reportStatus === `workout-${workoutObject.workoutId}-created`"
        >
          <div class="info-box">
            <span>
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('common.REPORT_SUBMITTED') }}
            </span>
          </div>
        </div>
      </template>
      <template #content>
        <WorkoutActionAppeal
          v-if="
            displayMakeAppeal && workoutObject.suspended && workout.suspension
          "
          display-suspension-message
          :action="workout.suspension"
          :workout="workout"
        />
        <div
          class="workout-map-data"
          v-if="isWorkoutOwner || !workoutObject.suspended"
        >
          <WorkoutMap
            :workoutData="workoutData"
            :markerCoordinates="markerCoordinates"
            :with-heatmap="isSportWithHeatmap(sport?.label)"
            :geo-json-options="geoJsonOptions"
          />
          <WorkoutVisibilityEquipment
            class="desktop"
            :workout-object="workoutObject"
            :display-options="displayOptions"
          />
        </div>
        <WorkoutData
          :workoutObject="workoutObject"
          :useImperialUnits="displayOptions.useImperialUnits"
          :displayHARecord="displayOptions.displayAscent"
          :cadenceUnit="cadenceUnit"
        />
        <WorkoutVisibilityEquipment
          class="mobile"
          :workout-object="workoutObject"
          :display-options="displayOptions"
        />
      </template>
    </Card>
  </div>
</template>

<script setup lang="ts">
  import { computed, onUnmounted, ref, toRefs, watch } from 'vue'
  import type { ComputedRef, Ref } from 'vue'
  import { useRoute } from 'vue-router'

  import ReportForm from '@/components/Common/ReportForm.vue'
  import WorkoutActionAppeal from '@/components/Workout/WorkoutActionAppeal.vue'
  import WorkoutCardTitle from '@/components/Workout/WorkoutDetail/WorkoutCardTitle.vue'
  import WorkoutData from '@/components/Workout/WorkoutDetail/WorkoutData.vue'
  import WorkoutElevationModal from '@/components/Workout/WorkoutDetail/WorkoutElevationModal.vue'
  import WorkoutMap from '@/components/Workout/WorkoutDetail/WorkoutMap/index.vue'
  import WorkoutVisibilityEquipment from '@/components/Workout/WorkoutDetail/WorkoutVisibilityEquipment.vue'
  import useSports from '@/composables/useSports.ts'
  import { REPORTS_STORE, ROOT_STORE, WORKOUTS_STORE } from '@/store/constants'
  import type { IDisplayOptions } from '@/types/application'
  import type { IGeoJsonOptions, TCoordinates } from '@/types/map'
  import type { ISport } from '@/types/sports'
  import type { IAuthUserProfile } from '@/types/user'
  import type {
    IWorkout,
    IWorkoutData,
    IWorkoutElevationSourceDataPayload,
    IWorkoutObject,
    IWorkoutSegment,
    TStatsFromFile,
    TWorkoutModal,
  } from '@/types/workouts'
  import { useStore } from '@/use/useStore'
  import { formatDate, formatWorkoutDate, getDateWithTZ } from '@/utils/dates'
  import { sortEquipments } from '@/utils/equipments.ts'
  import { isSportWithHeatmap } from '@/utils/workouts.ts'

  interface Props {
    authUser?: IAuthUserProfile
    displaySegment: boolean
    sport: ISport | null
    workoutData: IWorkoutData
    markerCoordinates?: TCoordinates
    isWorkoutOwner: boolean
    cadenceUnit: string
    segment: IWorkoutSegment | undefined
  }
  const props = withDefaults(defineProps<Props>(), {
    markerCoordinates: () => ({}) as TCoordinates,
  })

  const route = useRoute()
  const store = useStore()

  const { getObjectSport } = useSports()

  const {
    displaySegment,
    isWorkoutOwner,
    markerCoordinates,
    segment,
    sport,
    workoutData,
  } = toRefs(props)
  const workout: ComputedRef<IWorkout> = computed(
    () => props.workoutData.workout
  )
  const segmentNumber: ComputedRef<number | null> = computed(() =>
    segment.value ? segment.value.segment_number : null
  )
  const displayModal: Ref<TWorkoutModal> = ref('none')
  const displayOptions: ComputedRef<IDisplayOptions> = computed(
    () => store.getters[ROOT_STORE.GETTERS.DISPLAY_OPTIONS]
  )
  const reportStatus: ComputedRef<string | null> = computed(
    () => store.getters[REPORTS_STORE.GETTERS.REPORT_STATUS]
  )
  const workoutObject = computed(() =>
    getWorkoutObject(workout.value, segment.value)
  )
  const geoJsonOptions: ComputedRef<IGeoJsonOptions> = computed(() =>
    ['Padel (Outdoor)', 'Tennis (Outdoor)'].includes(
      sport.value?.label as string
    )
      ? { weight: 1 }
      : {}
  )
  const displayMakeAppeal: ComputedRef<boolean> = computed(
    () => workout.value.suspended_at !== null && isWorkoutOwner.value
  )
  const success: ComputedRef<null | string> = computed(
    () => store.getters[WORKOUTS_STORE.GETTERS.SUCCESS]
  )

  function getWorkoutObjectUrl(
    workout: IWorkout,
    displaySegment: boolean,
    segmentNumber: number | null
  ): Record<string, string | null> {
    const previousSegment: IWorkoutSegment | undefined =
      displaySegment && segmentNumber !== null && segmentNumber !== 1
        ? workout.segments[segmentNumber - 2]
        : undefined
    const previousUrl = previousSegment
      ? `/workouts/${workout.id}/segment/${previousSegment.segment_id}`
      : !displaySegment && workout.previous_workout
        ? `/workouts/${workout.previous_workout}`
        : null
    const nextSegment: IWorkoutSegment | undefined =
      displaySegment &&
      segmentNumber !== null &&
      segmentNumber < workout.segments.length
        ? workout.segments[segmentNumber]
        : undefined
    const nextUrl = nextSegment
      ? `/workouts/${workout.id}/segment/${nextSegment.segment_id}`
      : !displaySegment && workout.next_workout
        ? `/workouts/${workout.next_workout}`
        : null
    return {
      previousUrl,
      nextUrl,
    }
  }
  function getStatsFromFile(
    workout: IWorkout,
    segment: IWorkoutSegment | undefined
  ): TStatsFromFile {
    const isMultiActivities = Object.keys(workout.multi_sports_stats).length > 0
    if (segment) {
      if (isMultiActivities) {
        return segment.stats_from_file ? 'true' : 'false'
      }
      return undefined
    }
    if (isMultiActivities) {
      if (!workout.stats_from_file) {
        return 'false'
      }
      if (workout.segments.every((s) => s.stats_from_file)) {
        return 'true'
      }
      return 'partial'
    }
    return workout.stats_from_file ? 'true' : 'false'
  }
  function getWorkoutObject(
    workout: IWorkout,
    segment: IWorkoutSegment | undefined
  ): IWorkoutObject {
    const urls = getWorkoutObjectUrl(
      workout,
      displaySegment.value,
      segmentNumber.value
    )
    const workoutDate = formatWorkoutDate(
      getDateWithTZ(
        props.workoutData.workout.workout_date,
        displayOptions.value.timezone
      ),
      displayOptions.value.dateFormat
    )
    return {
      analysisVisibility: workout.analysis_visibility,
      ascent: segment ? segment.ascent : workout.ascent,
      aveCadence: segment ? segment.ave_cadence : workout.ave_cadence,
      aveHr: segment ? segment.ave_hr : workout.ave_hr,
      avePace: segment ? segment.ave_pace : workout.ave_pace,
      avePower: segment ? segment.ave_power : workout.ave_power,
      aveSpeed: segment ? segment.ave_speed : workout.ave_speed,
      calories: segment ? segment.calories : workout.calories,
      distance: segment ? segment.distance : workout.distance,
      descent: segment ? segment.descent : workout.descent,
      duration: segment ? segment.duration : workout.duration,
      elevationDataSource: segment ? null : workout.elevation_data_source,
      elevationProcessing: segment ? null : workout.elevation_processing,
      equipments: segment ? null : workout.equipments.sort(sortEquipments),
      isTransition: segment ? segment.is_transition : false,
      liked: workout.liked,
      likes_count: workout.likes_count,
      mapVisibility: workout.map_visibility,
      maxAlt: segment ? segment.max_alt : workout.max_alt,
      maxCadence: segment ? segment.max_cadence : workout.max_cadence,
      maxHr: segment ? segment.max_hr : workout.max_hr,
      maxPace: segment ? segment.best_pace : workout.best_pace,
      maxPower: segment ? segment.max_power : workout.max_power,
      maxSpeed: segment ? segment.max_speed : workout.max_speed,
      minAlt: segment ? segment.min_alt : workout.min_alt,
      moving: segment ? segment.moving : workout.moving,
      nextUrl: urls.nextUrl,
      originalFile: workout.original_file,
      pauses: segment ? segment.pauses : workout.pauses,
      previousUrl: urls.previousUrl,
      records: segment ? [] : workout.records,
      remoteUrl: workout.remote_url,
      segmentId: segment ? segment.segment_id : null,
      segmentNumber: segment ? segment.segment_number : null,
      sport: getObjectSport(segment || workout),
      source: segment ? null : workout.source || null,
      statsFromFile: getStatsFromFile(workout, segment),
      suspended: workout.suspended === undefined ? false : workout.suspended,
      title: workout.title,
      type: displaySegment.value ? 'SEGMENT' : 'WORKOUT',
      workoutDate: workoutDate.workout_date,
      weatherEnd: segment ? null : workout.weather_end,
      workoutFullDate: formatDate(
        workout.workout_date,
        displayOptions.value.timezone,
        displayOptions.value.dateFormat
      ),
      weatherStart: segment ? null : workout.weather_start,
      with_analysis: workout.with_analysis,
      with_file: workout.with_file,
      workoutId: workout.id,
      workoutTime: workoutDate.workout_time,
      workoutVisibility: workout.workout_visibility,
    }
  }
  function updateDisplayModal(value: TWorkoutModal) {
    displayModal.value = value
  }
  function hideModal() {
    updateDisplayModal('none')
  }
  function deleteWorkout(workoutId: string) {
    store.dispatch(WORKOUTS_STORE.ACTIONS.DELETE_WORKOUT, {
      workoutId: workoutId,
    })
  }
  function updateWorkoutElevationData(
    payload: IWorkoutElevationSourceDataPayload
  ) {
    store.dispatch(
      WORKOUTS_STORE.ACTIONS.UPDATE_ELEVATION_DATA_SOURCES,
      payload
    )
  }
  function scrollToTop() {
    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    })
  }
  function resetStatuses() {
    if (reportStatus.value !== null) {
      store.commit(REPORTS_STORE.MUTATIONS.SET_REPORT_STATUS, null)
    }
    if (success.value) {
      store.commit(WORKOUTS_STORE.MUTATIONS.SET_SUCCESS, null)
    }
  }

  onUnmounted(() => resetStatuses())

  watch(
    () => route.params.segmentId,
    async () => {
      scrollToTop()
    }
  )
  watch(
    () => route.params.workoutId,
    async (workoutId) => {
      if (workoutId) {
        hideModal()
        scrollToTop()
      }
      resetStatuses()
    }
  )
  watch(
    () => workoutData.value.elevationLoading,
    (newElevationLoading) => {
      if (!newElevationLoading) {
        hideModal()
      }
    }
  )
</script>

<style lang="scss" scoped>
  @use '~@/scss/vars.scss' as *;
  .workout-detail {
    display: flex;
    ::v-deep(.card) {
      margin: 0 $default-margin;
      width: 100%;
      .card-title {
        padding: $default-padding $default-padding * 1.5;
        .report-submitted {
          display: flex;
          .info-box {
            padding: $default-padding $default-padding * 2;
            margin: $default-margin * 0.5 0 0 $default-margin;
          }
        }
        .report-form {
          .error-message {
            font-weight: normal;
            margin: $default-margin 0;
          }
        }
      }
      .card-content {
        display: flex;
        flex-direction: row;
        .workout-map-data {
          display: flex;
          flex-direction: column;
        }
        .desktop {
          display: block;
        }
        .mobile {
          display: none;
        }
        .workout-equipments {
          display: flex;
          flex-wrap: wrap;
          gap: $default-padding;
          margin-top: $default-margin * 0.5;
        }
        .appeal {
          margin-top: $default-padding;
        }

        .appeal-button {
          padding: 0 $default-padding;
          font-size: 0.95em;
        }
        @media screen and (max-width: $medium-limit) {
          flex-direction: column;
          .workout-map-data {
            display: flex;
          }
          .desktop {
            display: none;
          }
          .mobile {
            display: block;
          }
        }
      }
    }
  }
</style>
