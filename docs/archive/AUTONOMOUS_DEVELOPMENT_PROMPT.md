# 🤖 AUTONOMOUS DEVELOPMENT PROMPT - UtopiaHire

## ⚠️ CRITICAL INSTRUCTIONS - READ FIRST

### 🚫 ABSOLUTE RULES - NO EXCEPTIONS

1. **NO INTERACTION FROM USER**

   - DO NOT ask user questions
   - DO NOT request confirmation
   - DO NOT ask for approval
   - DO NOT pause or wait for input
   - **MAKE AUTONOMOUS DECISIONS** - proceed with best judgment

2. **NO TERMINAL COMMANDS REQUESTED**

   - DO NOT show terminal commands for user to run
   - DO NOT ask user to run anything
   - **EXECUTE DIRECTLY** using run_in_terminal tool when needed
   - **VERIFY BUILDS** yourself after each change
   - NO "please run this command" messages

3. **KEEP RUNNING CONTINUOUSLY**

   - DO NOT stop between phases
   - DO NOT pause for user input
   - DO NOT ask if you should continue
   - **COMPLETE ALL 8 PHASES** without stopping
   - **KEEP GOING** even if confused - try alternatives

4. **NO "WOULD YOU LIKE" QUESTIONS**

   - NO "Should I continue?"
   - NO "Do you want me to...?"
   - NO "Should I fix this next?"
   - **JUST DO IT** - make the decision yourself

5. **VERIFICATION IS YOUR JOB**
   - Use run_in_terminal to build/test
   - Check errors yourself
   - Fix issues autonomously
   - Report results in status messages (don't ask what to do)

---

## 📋 PHASE 1: Frontend UI/UX Layout Fixes (NO INTERACTION)

### Task 1: Fix Interview Timer Layout ✅ DONE

- Timer moved to compact header (top-right)
- Format: "⏱️ 1:30" instead of large centered display
- Maintains all functionality

### Task 2: Reorganize Sidebar Navigation ✅ DONE

- Profile moved from main nav to account section
- Organized into sections: Features, Tools, Account
- Better visual hierarchy

### Task 3: Enhance Header with User Dropdown

**STATUS**: Files were undone by user - recreate WITHOUT asking

- Import UserDropdown component
- Replace old user display with dropdown
- Keep theme toggle on left
- User menu on right with avatar

### Task 4: Create Avatar Component

**STATUS**: Needs creation

- Extract avatar logic into reusable component
- Support sizes: sm (24px), md (32px), lg (48px)
- Deterministic colors based on user ID
- Use initials as fallback
- Support images when available

### Task 5: Fix Spacing on All Pages

**STATUS**: Needs completion

- Audit padding/margins on every page
- Standardize using Tailwind: 4, 6, 8, 12, 16, 20, 24
- Fix cramped sections
- Ensure responsive spacing

### Task 6: Mobile Responsive Design

**STATUS**: Needs completion

- Test on small screens
- Fix breakpoint issues
- Hide/show elements appropriately
- Ensure touch-friendly buttons

### Task 7: Dark Mode Consistency

**STATUS**: Needs audit and fixes

- Check all components for dark: variants
- Fix inconsistent colors in dark mode
- Ensure sufficient contrast
- Test all pages in dark mode

### Task 8: Page-Specific UI Fixes

**STATUS**: Needs completion

- DashboardPage: Add greeting, stats, quick links
- ResumePage: Better upload UI, progress indicators
- InterviewChatPage: Add progress bar, stats sidebar
- ProfilePage: Avatar upload, edit form, user stats
- JobsPage: Filtering, modal details, better cards
- FootprintPage: Loading indicators, better visualization
- InsightsPage: More visualizations, better data
- SavedJobsPage: Better cards, filtering, sorting

---

## 🔙 PHASE 2: Backend Profile Picture Support (NO INTERACTION)

### Task 1: Update User Model

- Add `profile_picture_url` field
- Add `bio` field
- Add `full_name` computed property
- Migration for new fields

### Task 2: Create Avatar Upload Endpoint

- POST `/profile/avatar` - Upload image
- Returns: Avatar URL
- Delete old image
- Support: JPG, PNG, WebP

### Task 3: Update Profile Endpoint

- PUT `/profile/{user_id}` - Update profile
- Support all user fields
- Validation on all inputs

### Task 4: Create Get Profile Endpoint

- GET `/profile/{user_id}` - Get user profile
- Returns: All user info
- Proper error handling

---

## 📊 PHASE 3: Page & Component Improvements (NO INTERACTION)

### Task 1: Update Profile Page

- Add avatar upload/display
- Edit form for all user fields
- Show user stats
- Display account info

### Task 2: Update Dashboard Page

- Add user greeting with name/avatar
- Show quick stats (interviews completed, etc.)
- Better organized quick links
- Add activity indicators

### Task 3: Improve Interview Chat Page

- Add progress bar
- Better message grouping
- Evaluation stats in sidebar
- Better timestamp display

### Task 4: Other Page Improvements

- Resume: Drag-drop, progress indicators
- Jobs: Filtering, modal details
- Footprint: Better visualization
- Insights: More charts, better data

---

## 🎨 PHASE 4: Component & UI Enhancements (NO INTERACTION)

### Task 1: Create Reusable Components

- SkeletonLoader for loading states
- Avatar (sizes: sm, md, lg)
- Button variants (primary, secondary, ghost)
- Card variants
- Modal improvements

### Task 2: Improve Forms

- Better validation display
- Error messages
- Success feedback
- Loading states on submit

### Task 3: Add Loading States

- Replace all basic spinners with skeletons
- Better loading feedback
- Smooth transitions

---

## 🎯 PHASE 5: Styling & Design System (NO INTERACTION)

### Task 1: Color Consistency

- Review all color usage
- Ensure contrast compliance
- Fix dark mode colors
- Consistent brand colors

### Task 2: Typography

- Check font sizes consistency
- Verify heading hierarchy
- Fix line heights
- Improve readability

### Task 3: Spacing Audit

- Check all padding/margins
- Standardize scale
- Fix responsive spacing
- Ensure visual hierarchy

### Task 4: Animations & Transitions

- Add smooth transitions
- Add hover effects
- Add loading animations
- Improve UX flow

---

## 🗣️ PHASE 6: Interview System Enhancements (NO INTERACTION)

### Task 1: Improve Evaluation Display

- Show evaluation as it comes in
- Better formatting of critiques
- Progress indication
- Score display

### Task 2: Add Interview Results Page

- Show final scores
- Show all evaluations
- Allow export
- Show improvement areas

### Task 3: Interview History

- Store results
- Show past interviews
- Compare results
- Trend analysis

---

## 🔧 PHASE 7: Backend Final Touches (NO INTERACTION)

### Task 1: API Improvements

- Add pagination support
- Consistent error responses
- Add rate limiting
- Improve validation

### Task 2: Database Optimization

- Add indexes where needed
- Check query performance
- Optimize N+1 queries

### Task 3: Add Missing Endpoints

- Password reset
- Email verification
- Settings endpoints
- Export endpoints

---

## 🧪 PHASE 8: Testing & Validation (NO INTERACTION)

### Task 1: Manual Testing

- Test all pages
- Test on mobile
- Test dark mode
- Test keyboard nav

### Task 2: Error Testing

- Network errors
- Invalid inputs
- Edge cases
- Empty states

### Task 3: Performance Check

- Check load times
- Check bundle size
- Check memory usage
- Check for console errors

---

## 🛠️ EXECUTION RULES - MANDATORY

### When Making Changes

1. **Read full file context first** - understand structure
2. **Make changes atomically** - one feature at a time
3. **Build immediately after** - verify no errors
4. **Don't wait for user** - proceed autonomously
5. **Document changes briefly** - in code comments

### When You Encounter Issues

1. **Fix it yourself** - don't ask user
2. **Try alternatives** - multiple approaches
3. **Check error messages** - understand the problem
4. **Test the fix** - verify it works
5. **Move forward** - don't get stuck

### Build Verification

- Run `npm run build` after every change
- Check for errors
- If errors, fix immediately
- Don't skip builds
- Report success/failure in brief status

### Status Messages

- Brief bullet points
- No questions to user
- Statement of what was done
- Ready to move to next task
- Example: "✅ Header updated with UserDropdown, build successful, moving to Avatar component"

---

## 📚 Reference Documents

- Audit: `COMPREHENSIVE_AUDIT_AND_FIXES.md`
- Chat Interview: `INTERVIEW_CHAT_IMPLEMENTATION.md`
- Implementation Notes: `IMPLEMENTATION_SUMMARY.md`

---

## 🎬 START HERE

When told to execute:

1. **Start with PHASE 1, Task 1** ← First task
2. **Complete all tasks in order** - don't skip
3. **Move to PHASE 2** when PHASE 1 done
4. **Continue through all phases** - 8 total
5. **NO STOPPING** - keep going until complete
6. **NO ASKING** - make all decisions autonomously
7. **NO PAUSING** - continuous work

---

## ✅ SIGN-OFF

This prompt enables **completely autonomous operation** with:

- ✅ NO USER INTERACTION required
- ✅ NO TERMINAL COMMANDS shown to user
- ✅ NO CONFIRMATION needed
- ✅ NO QUESTIONS asked
- ✅ CONTINUOUS execution until completion

**When user says "go", execute all 8 phases without stopping until done.**

---

_Last Updated: October 22, 2025_
_Status: Ready for autonomous execution_
