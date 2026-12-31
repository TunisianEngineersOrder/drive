import { Button, MenuItem } from "@gouvfr-lasuite/ui-components";
import { Meet } from "@gouvfr-lasuite/ui-components/icons";
import { useTranslation } from "react-i18next";

import { errorToCode } from "@/features/api/APIError";
import { fetchAPI } from "@/features/api/fetchApi";
import { useConfig } from "@/features/config/ConfigProvider";
import {
  addToast,
  ToasterItem,
} from "@/features/ui/components/toaster/Toaster";
import { useClipboard } from "@/hooks/useCopyToClipboard";

/** Time to come back from the meeting and copy its link. */
const LINK_SHOWN_FOR = 5 * 60 * 1000;

/** Create a meeting and open it in a new tab. Its link stays offered here. */
export const useStartMeeting = () => {
  const { config } = useConfig();
  const { t } = useTranslation();
  const copy = useClipboard();

  return async () => {
    // Opened before the request: a tab opened after it is blocked as a popup.
    const tab = window.open("about:blank", "_blank");
    try {
      const response = await fetchAPI("oit/meetings/", { method: "POST" });
      const { url } = (await response.json()) as { url: string };
      if (tab) {
        tab.opener = null;
        tab.location.replace(url);
      }
      addToast(
        <ToasterItem closeButton>
          <span>{t(tab ? "oit.meeting.created" : "oit.meeting.blocked")}</span>
          {!tab && (
            <Button size="small" href={url} target="_blank" rel="noopener">
              {t("oit.meeting.join")}
            </Button>
          )}
          {/* On a click, because Safari refuses to copy without one. */}
          <Button
            size="small"
            variant="secondary"
            onClick={() => copy(url, t("oit.meeting.copied"))}
          >
            {t("oit.meeting.copy")}
          </Button>
        </ToasterItem>,
        { autoClose: LINK_SHOWN_FOR },
      );
    } catch (error) {
      tab?.close();
      const app = config?.OIT_APPS?.meet;
      if (errorToCode(error) === "meet_account_missing") {
        addToast(
          <ToasterItem closeButton>
            <span>{t("oit.meeting.first_time")}</span>
            {app && (
              <Button size="small" href={app} target="_blank" rel="noopener">
                {t("oit.meeting.open_app")}
              </Button>
            )}
          </ToasterItem>,
          { autoClose: false },
        );
        return;
      }
      addToast(
        <ToasterItem type="error">
          <span>{t("oit.meeting.failed")}</span>
        </ToasterItem>,
      );
    }
  };
};

/** One entry for a menu, or nothing when the instance is not linked to Meet. */
export const useMeetingMenuItem = (): MenuItem[] => {
  const { config } = useConfig();
  const { t } = useTranslation();
  const startMeeting = useStartMeeting();

  if (!config?.OIT_MEET_ENABLED) {
    return [];
  }
  return [
    {
      icon: <Meet />,
      label: t("oit.meeting.start"),
      callback: () => void startMeeting(),
    },
  ];
};
