package com.company.meetingroomdisplay

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class MeetingDto(
    val id: String,
    @SerialName("room_id") val roomId: String,
    val topic: String,
    val organizer: String,
    @SerialName("start_at") val startAt: String,
    @SerialName("end_at") val endAt: String,
)

@Serializable
data class DisplayConfigDto(
    @SerialName("background_color") val backgroundColor: String = "#0D1117",
    @SerialName("panel_color") val panelColor: String = "#161B22",
    @SerialName("text_color") val textColor: String = "#FFFFFF",
    @SerialName("secondary_text_color") val secondaryTextColor: String = "#9BA7B4",
    @SerialName("theme_color") val themeColor: String = "#4C8DFF",
    @SerialName("available_status_color") val availableStatusColor: String = "#27AE60",
    @SerialName("in_use_status_color") val inUseStatusColor: String = "#E74C3C",
    @SerialName("upcoming_status_color") val upcomingStatusColor: String = "#F2C94C",
    @SerialName("background_image_url") val backgroundImageUrl: String? = null,
    @SerialName("background_overlay") val backgroundOverlay: Float = 0.35f,
    @SerialName("agenda_side") val agendaSide: String = "right",
    @SerialName("agenda_width_percent") val agendaWidthPercent: Int = 38,
    @SerialName("main_vertical_alignment") val mainVerticalAlignment: String = "space_between",
    @SerialName("content_padding") val contentPadding: Int = 28,
    val version: String = "default",
)

@Serializable
data class RoomScheduleDto(
    @SerialName("room_id") val roomId: String,
    @SerialName("room_name") val roomName: String,
    @SerialName("room_capacity") val roomCapacity: Int? = null,
    val state: String,
    val now: String,
    val current: MeetingDto? = null,
    val next: MeetingDto? = null,
    val meetings: List<MeetingDto> = emptyList(),
    @SerialName("display_config") val displayConfig: DisplayConfigDto = DisplayConfigDto(),
)

@Serializable
data class RoomInfoDto(
    @SerialName("room_id") val roomId: String,
    val name: String,
    val capacity: Int? = null,
)

@Serializable
data class EnrollmentRequestDto(
    @SerialName("device_id") val deviceId: String,
    @SerialName("device_name") val deviceName: String,
    @SerialName("room_id") val roomId: String,
)

@Serializable
data class EnrollmentResultDto(
    @SerialName("device_token") val deviceToken: String,
    val room: RoomInfoDto,
)
