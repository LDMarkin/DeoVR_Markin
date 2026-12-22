# Search and play a free video / Поиск и воспроизведение бесплатного видео
Feature: DeoVR free video playback

  @e2e
  Scenario: An unauthorized user finds and plays a free video
    Given a browser is open
    And the DeoVR home page is open

    When a search for the video is submitted
    Then the free video should be in the search results

    When the video is opened from the search results
    Then the page of this video should be open

    When the Play button is clicked
    Then the player should switch to the playing state
    And the playback time should advance by at least 5 seconds
    And the picture in the player should change
    And all network requests should complete without errors
