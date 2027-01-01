// app/settings/about.tsx
import { Alert, Linking, StyleSheet, Text, View } from 'react-native';
import Constants from 'expo-constants';
import { useTheme } from '@/contexts/theme-context';
import { ToolScreen } from '@/components/tool-ui';
import { BrandMark } from '@/components/brand-mark';
import { SettingsGroup, SettingsRow } from '@/components/settings-list';
import { Spacing, Type } from '@/lib/theme';
import { openStoreReviewPage } from '@/lib/review-prompt';

// Both stores require the privacy policy to be reachable from inside the app.
// Their listings link to the same pages.
const PRIVACY_URL = 'https://www.zerohorizon.studio/works/detail/scan-kit/privacy-policy';
const SUPPORT_URL = 'https://www.zerohorizon.studio/works/detail/scan-kit/support';

/** Opens a page in the browser: the app itself never goes online. */
async function openPage(url: string) {
  try {
    await Linking.openURL(url);
  } catch {
    Alert.alert('Couldn’t open the page', `You can find it at ${url.replace('https://www.', '')}`);
  }
}

async function rate() {
  if (!(await openStoreReviewPage())) {
    Alert.alert('Couldn’t open the store', 'You can rate Scan Kit from its page in the App Store or Google Play.');
  }
}

export default function AboutScreen() {
  const { colors } = useTheme();
  const version = Constants.expoConfig?.version ?? '1.0.0';

  return (
    <ToolScreen title="About">
      <View style={styles.hero}>
        <BrandMark size={88} />
        <Text style={[styles.appName, { color: colors.text }]}>Scan Kit</Text>
        <Text style={[Type.subhead, { color: colors.muted }]}>Version {version}</Text>
        <Text style={[Type.callout, styles.desc, { color: colors.subtext }]}>
          A fast document scanner that works offline. Scan, organize, export and share your documents, with no account and no cloud.
        </Text>
      </View>

      <SettingsGroup title="Your data">
        <SettingsRow icon="phone-portrait-outline" hue="green" label="Stored on this device" description={'Scans never leave your phone unless you share\u00A0them.'} />
        <SettingsRow icon="cloud-offline-outline" hue="blue" label="Works offline" description={'Scanning, text recognition and export need no\u00A0connection.'} />
        <SettingsRow
          icon="document-text-outline"
          hue="indigo"
          label="Privacy policy"
          description="Opens in your browser."
          accessory={{ type: 'chevron' }}
          onPress={() => openPage(PRIVACY_URL)}
          last
        />
      </SettingsGroup>

      <SettingsGroup title="Support">
        <SettingsRow
          icon="help-circle-outline"
          hue="blue"
          label="Get help"
          description={'Common questions, and how to contact\u00A0us.'}
          accessory={{ type: 'chevron' }}
          onPress={() => openPage(SUPPORT_URL)}
        />
        <SettingsRow
          icon="star-outline"
          hue="amber"
          label="Rate Scan Kit"
          description={'A rating helps other people find the\u00A0app.'}
          accessory={{ type: 'chevron' }}
          onPress={rate}
          last
        />
      </SettingsGroup>
    </ToolScreen>
  );
}

const styles = StyleSheet.create({
  hero: { alignItems: 'center', paddingTop: Spacing.xl, paddingHorizontal: Spacing.lg },
  appName: { fontSize: 26, fontWeight: '800', marginTop: Spacing.xl, marginBottom: Spacing.xs },
  desc: { textAlign: 'center', lineHeight: 22, marginTop: Spacing.lg },
});
