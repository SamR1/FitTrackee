<template>
  <div id="admin-app" class="admin-card">
    <Card>
      <template #title>{{ $t('admin.APP_CONFIG.TITLE') }}</template>
      <template #content>
        <form class="admin-form" @submit.prevent="onSubmit">
          <label for="admin_contact">
            {{ $t('admin.APP_CONFIG.ADMIN_CONTACT') }}:
            <input
              class="no-contact"
              v-if="!edition && !appData.admin_contact"
              :value="$t('admin.APP_CONFIG.NO_CONTACT_EMAIL')"
              disabled
            />
            <input
              v-else
              id="admin_contact"
              name="admin_contact"
              type="email"
              v-model="appData.admin_contact"
              :disabled="!edition"
            />
          </label>
          <label for="max_users">
            {{ $t('admin.APP_CONFIG.MAX_USERS_LABEL') }}:
            <input
              id="max_users"
              name="max_users"
              type="number"
              min="0"
              max="2147483647"
              v-model="appData.max_users"
              :disabled="!edition"
            />
          </label>
          <div class="admin-help">
            <span class="info-box">
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('admin.APP_CONFIG.MAX_USERS_HELP') }}
            </span>
          </div>
          <label for="max_single_file_size">
            {{ $t('admin.APP_CONFIG.SINGLE_UPLOAD_MAX_SIZE_LABEL') }}:
            <input
              id="max_single_file_size"
              name="max_single_file_size"
              type="number"
              step="0.1"
              min="0"
              max="2047"
              v-model="appData.max_single_file_size"
              :disabled="!edition"
            />
          </label>
          <label for="max_zip_file_size">
            {{ $t('admin.APP_CONFIG.ZIP_UPLOAD_MAX_SIZE_LABEL') }}:
            <input
              id="max_zip_file_size"
              name="max_zip_file_size"
              type="number"
              step="0.1"
              min="0"
              max="2047"
              v-model="appData.max_zip_file_size"
              :disabled="!edition"
            />
          </label>
          <label for="file_limit_import">
            {{ $t('admin.APP_CONFIG.MAX_FILES_IN_ZIP_LABEL') }}:
            <input
              id="file_limit_import"
              name="file_limit_import"
              type="number"
              min="0"
              max="2147483647"
              v-model="appData.file_limit_import"
              :disabled="!edition"
            />
          </label>
          <label for="file_sync_limit_import">
            {{ $t('admin.APP_CONFIG.MAX_SYNC_FILES_IN_ZIP_LABEL') }}:
            <input
              id="file_sync_limit_import"
              name="file_sync_limit_import"
              type="number"
              min="0"
              max="2147483647"
              v-model="appData.file_sync_limit_import"
              :disabled="!edition"
            />
          </label>
          <div
            class="admin-help"
            v-if="appData.file_sync_limit_import == appData.file_limit_import"
          >
            <span class="info-box">
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('admin.APP_CONFIG.ASYNCHRONOUS_UPLOAD_DISABLED') }}
            </span>
          </div>
          <label for="stats_workouts_limit">
            {{ $t('admin.APP_CONFIG.STATS_WORKOUTS_LIMIT_LABEL') }}:
            <input
              id="stats_workouts_limit"
              name="stats_workouts_limit"
              type="number"
              min="0"
              max="2147483647"
              v-model="appData.stats_workouts_limit"
              :disabled="!edition"
            />
          </label>
          <div class="admin-help">
            <span class="info-box">
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('admin.APP_CONFIG.STATS_WORKOUTS_LIMIT_HELP') }}
            </span>
          </div>
          <label for="global_map_workouts_limit">
            {{ $t('admin.APP_CONFIG.GLOBAL_MAP_WORKOUTS_LIMIT_LABEL') }}:
            <input
              id="global_map_workouts_limit"
              name="global_map_workouts_limit"
              type="number"
              min="1"
              max="50000"
              v-model="appData.global_map_workouts_limit"
              :disabled="!edition"
            />
          </label>
          <div class="admin-help">
            <span class="info-box">
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('admin.APP_CONFIG.GLOBAL_MAP_WORKOUTS_LIMIT_HELP') }}
            </span>
          </div>
          <label for="max_image_size">
            {{ $t('admin.APP_CONFIG.MAX_IMAGE_SIZE_LABEL') }}:
            <input
              id="max_image_size"
              name="max_image_size"
              type="number"
              min="0"
              max="2147483647"
              v-model="appData.max_image_size"
              :disabled="!edition"
            />
          </label>
          <label class="about-label" for="about">
            {{ $t('admin.ABOUT.TEXT') }}:
          </label>
          <span class="textarea-description">
            {{ $t('admin.ABOUT.DESCRIPTION') }}
            {{ $t('common.MARKDOWN_SYNTAX_CAN_BE_USED') }}
          </span>
          <CustomTextArea
            v-if="edition"
            id="about"
            name="about"
            :input="appData.about"
            rows="10"
            with-markdown
            :with-markdown-info="'none'"
            use-convert
            @updateValue="updateAbout"
          />
          <div
            v-else
            v-html="
              appData.about
                ? convertToMarkdown(appData.about)
                : $t('admin.NO_TEXT_ENTERED')
            "
            class="textarea-content"
          />
          <label class="privacy-policy-label" for="privacy_policy">
            {{ capitalize($t('privacy_policy.TITLE')) }}:
          </label>
          <span class="textarea-description">
            {{ $t('admin.PRIVACY_POLICY_DESCRIPTION') }}
            {{ $t('common.MARKDOWN_SYNTAX_CAN_BE_USED') }}
          </span>
          <CustomTextArea
            v-if="edition"
            id="privacy_policy"
            name="privacy_policy"
            :input="appData.privacy_policy"
            rows="20"
            with-markdown
            :with-markdown-info="'none'"
            use-convert
            @updateValue="updatePrivacyPolicy"
          />
          <div
            v-else
            v-html="
              appData.privacy_policy
                ? convertToMarkdown(appData.privacy_policy)
                : $t('admin.NO_TEXT_ENTERED')
            "
            class="textarea-content"
          />
          <ErrorMessage :message="errorMessages" v-if="errorMessages" />
          <div v-if="edition" class="admin-help application-restart-help">
            <span class="info-box">
              <i class="fa fa-info-circle" aria-hidden="true" />
              {{ $t('admin.APPLICATION_MAY_BE_RESTARTED_AFTER_CHANGES') }}
            </span>
          </div>
          <div class="form-buttons" v-if="edition">
            <button class="confirm" type="submit">
              {{ $t('buttons.SUBMIT') }}
            </button>
            <button class="cancel" @click.prevent="onCancel">
              {{ $t('buttons.CANCEL') }}
            </button>
          </div>
          <div class="form-buttons" v-else>
            <button
              class="confirm"
              @click.prevent="$router.push('/admin/application/edit')"
            >
              {{ $t('buttons.EDIT') }}
            </button>
            <button class="cancel" @click.prevent="$router.push('/admin')">
              {{ $t('admin.BACK_TO_ADMIN') }}
            </button>
          </div>
        </form>
      </template>
    </Card>
  </div>
</template>

<script setup lang="ts">
  import { capitalize, reactive, onBeforeMount, toRefs } from 'vue'
  import type { Reactive } from 'vue'
  import { useRouter } from 'vue-router'

  import useApp from '@/composables/useApp'
  import { ROOT_STORE } from '@/store/constants'
  import type { TAppConfig, TAppConfigForm } from '@/types/application'
  import type { ICustomTextareaData } from '@/types/forms.ts'
  import { useStore } from '@/use/useStore'
  import { getFileSizeInMB } from '@/utils/files'
  import { convertToMarkdown } from '@/utils/inputs'

  interface Props {
    edition?: boolean
  }
  const props = withDefaults(defineProps<Props>(), {
    edition: false,
  })
  const { edition } = toRefs(props)

  const router = useRouter()
  const store = useStore()

  const { appConfig, errorMessages } = useApp()

  const appData: Reactive<TAppConfigForm> = reactive({
    admin_contact: '',
    federation_enabled: false,
    max_users: 0,
    max_image_size: 0,
    max_single_file_size: 0,
    max_zip_file_size: 0,
    file_limit_import: 0,
    file_sync_limit_import: 0,
    about: '',
    privacy_policy: '',
    stats_workouts_limit: 0,
    global_map_workouts_limit: 10000,
  })

  function updateForm(appConfig: TAppConfig) {
    Object.keys(appData).forEach((key) => {
      if (
        [
          'max_image_size',
          'max_single_file_size',
          'max_zip_file_size',
        ].includes(key)
      ) {
        // eslint-disable-next-line @typescript-eslint/ban-ts-comment
        // @ts-ignore
        appData[key] = getFileSizeInMB(appConfig[key])
      } else if (['about', 'privacy_policy'].includes(key)) {
        // eslint-disable-next-line @typescript-eslint/ban-ts-comment
        // @ts-ignore
        appData[key] = appConfig[key] === null ? '' : appConfig[key]
      } else {
        // eslint-disable-next-line @typescript-eslint/ban-ts-comment
        // @ts-ignore
        appData[key] = appConfig[key]
      }
    })
  }
  function updateAbout(textareaData: ICustomTextareaData) {
    appData.about = textareaData.value
  }
  function updatePrivacyPolicy(textareaData: ICustomTextareaData) {
    appData.privacy_policy = textareaData.value
  }
  function onCancel() {
    updateForm(appConfig.value)
    store.commit(ROOT_STORE.MUTATIONS.EMPTY_ERROR_MESSAGES)
    router.push('/admin/application')
  }
  function onSubmit() {
    const formData: TAppConfigForm = { ...appData }
    formData.max_image_size *= 1048576
    formData.max_single_file_size *= 1048576
    formData.max_zip_file_size *= 1048576
    store.dispatch(ROOT_STORE.ACTIONS.UPDATE_APPLICATION_CONFIG, formData)
  }

  onBeforeMount(() => {
    if (appConfig.value) {
      updateForm(appConfig.value)
    }
  })
</script>

<style lang="scss" scoped>
  @use '~@/scss/vars.scss' as *;

  #admin-app {
    .application-restart-help {
      margin-top: $default-margin;
    }
    .no-contact {
      font-style: italic;
    }

    textarea {
      margin-bottom: $default-padding;
    }
    .textarea-description {
      font-style: italic;
    }
    .textarea-content {
      margin-bottom: $default-margin;
      padding: $default-padding;
    }
  }

  .no-contact {
    font-style: italic;
  }

  .form-buttons {
    margin-top: $default-margin;
  }
</style>
