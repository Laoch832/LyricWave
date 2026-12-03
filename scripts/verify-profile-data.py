#!/usr/bin/env python3
"""Validate packaged profile data and frozen compatibility snapshots without a device."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'host-applemusic/src/main/resources/host-profiles'

RETIRED_STABLE_INDEXED_ROLES = {
    'classes': {'CJK_KARAOKE_ANIMATION_OWNER', 'CJK_UNICODE_BLOCK_HELPER_OWNER'},
    'methods': {'CJK_KARAOKE_ANIMATION_METHOD', 'CJK_UNICODE_BLOCK_HELPER_METHOD'},
    'methodContracts': {'cjk-karaoke-animation-method', 'cjk-unicode-block-predicate-method'},
}

def main():
    index = json.loads((DIRECTORY/'index.json').read_text(encoding='utf-8'))
    assert index['schemaVersion'] == 1
    tuples = set()
    target_count = 0
    for filename in index['profiles']:
        path = (DIRECTORY/filename).resolve()
        assert path.parent == DIRECTORY.resolve()
        profile = json.loads(path.read_text(encoding='utf-8'))
        key = (profile['packageName'],profile['versionName'],profile['versionCode'])
        assert key not in tuples, f'duplicate tuple: {key}'
        tuples.add(key)
        assert filename == f"{key[1]}-{key[2]}.json"
        assert profile['schemaVersion'] == 1
        assert profile['family'] in ('legacy-activity', 'fragment-content')
        assert profile['verification']['version_code'] == str(key[2])
        legacy_lyrics = profile['family'] == 'legacy-activity' or 'beta' in profile['versionName'].lower()
        component_sections = {'lyricsComponent', 'lyricsComponentLocalClock',
                              'lyricsDirectEntry', 'lyricsComponentPresentation'}
        if legacy_lyrics:
            assert component_sections.isdisjoint(profile), f'legacy lyrics cannot enable the component: {filename}'
        elif profile['productionEnabled']:
            assert component_sections.issubset(profile), f'missing stable renderer contract: {filename}'
            assert {'lyricBlur', 'lyricWrapSweep', 'lyricBackgroundHighlight',
                    'cjk'}.issubset(profile), f'missing native fallback effect contracts: {filename}'
            pronunciation = profile.get('lyricPronunciation', {})
            assert 'requestLyrics' in pronunciation.get('methods', {}), f'missing official pronunciation request: {filename}'
        if 'lyricWrapSweep' in profile:
            wrap = profile['lyricWrapSweep']
            assert wrap.get('contractVersion') == 1, f'missing wrap sweep contract: {filename}'
            required_wrap = {
                'methods': {'build', 'update', 'rushUpdate', 'fadeUpdate', 'staticMask', 'rebind', 'bind', 'recycle', 'document',
                            'clearMasks', 'textView', 'maskUpdate', 'animationTag', 'mediaBrowser',
                            'mediaPosition', 'seek', 'pause', 'pauseRequested', 'resume'},
                'fields': {'topMasks', 'bottomMasks', 'maskFirst', 'maskLast', 'wordBegin', 'wordDuration',
                           'bindingRoot', 'holderBinding', 'adapterCallback', 'callbackFragment', 'featherPixels',
                           'listenerMask', 'listenerColors', 'listenerFeather', 'listenerRtl', 'wordText', 'wordAnimator',
                           'words', 'backgroundWords', 'pronunciationWords', 'pronunciationBackgroundWords',
                           'foregroundInactiveColors', 'backgroundInactiveColors', 'fadeMask'},
            }
            for group, roles in required_wrap.items():
                assert roles <= wrap.get(group, {}).keys(), f'missing wrap sweep {group}: {filename}'
            assert profile['productionEnabled'], f'wrap sweep must use an enabled exact profile: {filename}'
        if 'bufferedDrmRecovery' in profile:
            buffered = profile['bufferedDrmRecovery']
            assert key[0] == 'com.apple.android.music' and profile['productionEnabled']
            assert (buffered['verification']['versionName'], buffered['verification']['versionCode']) == key[1:]
            assert buffered['contractVersion'] == 1
            assert buffered['verification']['deviceValidated'] is False
            assert len(buffered['verification']['apkSha256']) == 64
            assert {'fatal', 'initializeSink', 'render', 'rendererState', 'hostError', 'hostSelect', 'hostSeek', 'hostPlay',
                    'sinkHandleBuffer', 'sinkConfigure', 'sinkGetCurrentPositionUs', 'downloaded', 'hostRemoveCache'} <= buffered['methods'].keys()
            assert {'sink', 'offset', 'inputFormat', 'internalEnabled', 'internalWants', 'hostPlayer', 'engineInternal'} <= buffered['fields'].keys()
            assert buffered['verification']['classes']
        if 'nextAssetPreload' in profile:
            preload = profile['nextAssetPreload']
            assert key[0] == 'com.apple.android.music' and profile['productionEnabled']
            assert (preload['verification']['versionName'], preload['verification']['versionCode']) == key[1:]
            assert preload['contractVersion'] == 1
            assert preload['verification']['deviceValidated'] is False
            assert len(preload['verification']['apkSha256']) == 64
            assert {'source','manager','callback','queue','queueItem','item','playerOwner','engine'} <= preload['types'].keys()
            assert {'handler','manager','queue','listener','player','callbacks'} <= preload['fields'].keys()
            assert preload['verification']['classes']
        if 'playbackRendererRefresh' in profile:
            refresh = profile['playbackRendererRefresh']
            assert refresh.get('contractVersion') == 1
            assert {'refresh', 'disabled', 'positionReset', 'reset', 'streamChanged'} <= refresh.get('methods', {}).keys()
            assert {'handler'} <= refresh.get('fields', {}).keys()
            assert profile['productionEnabled']
            assert refresh.get('verification', {}).get('rendererError') == -25
            assert len(refresh['verification'].get('apkSha256', '')) == 64
        artist_targets = profile['hookTargets'].get('ARTIST_SURFACE_CLASSES', [])
        artist_roles = [target['runtimeMemberNames'].get('ARTIST_RUNTIME_ROLE') for target in artist_targets]
        compose_roles = {'compose_profile_view_model', 'compose_profile_success_state'}
        if 'artistComposeProfile' in profile or compose_roles.intersection(artist_roles):
            assert all(artist_roles.count(role) == 1 for role in compose_roles), f'incomplete Compose artist roles: {filename}'
            contract = profile.get('artistComposeProfile', {})
            assert contract.get('contractVersion') == 1, f'missing Compose artist contract: {filename}'
            required = {
                'methods': {'setUiState', 'headerData', 'shelves', 'entityType', 'entityTitle', 'entityViews', 'viewEntities'},
                'fields': {'id', 'title', 'header', 'shelves', 'entity', 'revision'},
                'constructors': {'success'},
            }
            for group, roles in required.items():
                assert roles <= contract.get(group, {}).keys(), f'missing Compose artist {group}: {filename}'
            assert contract.get('artistType') and contract.get('topSongsView'), f'missing Compose artist semantic keys: {filename}'
        if not profile['productionEnabled']:
            assert not any(profile['capabilities'].values())
        if profile['productionEnabled'] and profile['family'] == 'fragment-content':
            for point in ('LOCAL_MEDIA_PLAYER_METADATA_UPDATED', 'LOCAL_MEDIA_PLAYER_INDEX_CHANGED',
                          'LOCAL_MEDIA_PLAYER_CONTROLLER_STATE'):
                targets = profile['hookTargets'].get(point, [])
                assert targets, f'missing required metadata bootstrap: {filename}/{point}'
                for target in targets:
                    assert target['methodName'] and target['parameterTypeNames'] is not None
                    assert target['returnTypeName'] == 'void' and target['isStatic'] is False
                    assert not target['allowFirstMatch']
            state = profile['hookTargets']['LOCAL_MEDIA_PLAYER_CONTROLLER_STATE'][0]['runtimeMemberNames']
            required = ('PLAYER_CURRENT_ITEM', 'QUEUE_ITEM_ITEM', 'QUEUE_ITEM_ID', 'MEDIA_ITEM_GENRE_NAME',
                        'MEDIA_ITEM_DURATION', 'MEDIA_ITEM_TITLE', 'MEDIA_ITEM_SUBSCRIPTION_STORE_ID',
                        'MEDIA_ITEM_PERSISTENT_ID', 'MEDIA_ITEM_ARTIST_NAME')
            assert all(state.get(f'PLAYBACK_{member}_METHOD') for member in required), f'missing playback getters: {filename}'
        for point,targets in profile['hookTargets'].items():
            for target in targets:
                target_count += 1
                assert target['className'] and target['contractId'] == point
                assert target['resolutionPolicy'] in ('legacy-reviewed-candidates','exact-required','reviewed-fallback')
                if target['parameterTypeNames'] is not None and target['parameterCount'] is not None:
                    assert len(target['parameterTypeNames']) == target['parameterCount']
        baseline_path = ROOT/'host-applemusic/src/test/resources/baseline'/filename
        assert profile['chrome']['resources'] and profile['settings']['fragmentClass']
        assert len(profile['legacyFirstMatchExceptions']) == len(set(profile['legacyFirstMatchExceptions']))
        if not baseline_path.is_file():
            assert profile.get('ambiguityPolicy', 'reject-ambiguous') == 'reject-ambiguous'
            assert not profile.get('legacyFirstMatchExceptions'), 'new profiles cannot inherit first-match exceptions'
            for target_list in profile['hookTargets'].values():
                assert all(not target['allowFirstMatch'] for target in target_list), 'new profiles must reject ambiguous members'
            for symbol, contract in profile['indexed'].get('methodContracts', {}).items():
                assert symbol and contract['owner'] and contract['name'] and contract['returns']
                assert isinstance(contract['static'], bool) and isinstance(contract['parameters'], list)
                assert all(isinstance(value, str) and value for value in contract['parameters'])
            for symbol, contract in profile['indexed'].get('fieldContracts', {}).items():
                assert symbol and all(contract[key] for key in ('owner', 'name', 'type'))
        if baseline_path.is_file():
            baseline = json.loads(baseline_path.read_text(encoding='utf-8'))
            indexed = baseline['indexed']
            if not legacy_lyrics:
                for group, roles in RETIRED_STABLE_INDEXED_ROLES.items():
                    for role in roles:
                        indexed.get(group, {}).pop(role, None)
            assert profile['indexed'] == indexed, f'indexed baseline drift: {filename}'
            for point,targets in baseline['hookTargets'].items():
                current = profile['hookTargets'][point]
                assert len(current) == len(targets), f'candidate count drift: {filename}/{point}'
                for old,new in zip(targets,current):
                    assert all(new[key] == value for key,value in old.items()), f'target/order drift: {filename}/{point}'
    print(f'PASS: {len(tuples)} exact profiles, {target_count} targets; frozen indexed/HLE data and candidate order preserved')

if __name__ == '__main__':
    main()
