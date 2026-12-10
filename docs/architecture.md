# Smart Nursery Assistant — System Architecture

**Program:** IEEE WIE JS Mentorship Program 2026  
**Track:** AI & Programming  
**Status:** Updated proposed architecture  
**Last Updated:** 2026-12-10

## 1. System Overview

Smart Nursery Assistant is planned as a responsive, Arabic-first web application, primarily accessed through an Android smartphone browser.

The owner accesses the application through a login screen before entering the main application.

After accessing the application, the owner can register individual plants, submit images, receive AI-assisted assessments, access plant-care information, communicate with a conversational assistant, and manage plant records.

The architecture is divided into the following main components.

## 2. Main Components

### 2.1 User Interface

Provides the screens through which the owner can:
- Access the application through the login screen.
- View registered plants.
- Add an individual plant.
- Select a plant for inspection.
- Submit plant images.
- View assessment results and care guidance.
- Communicate with the conversational assistant in Arabic or English.
- Review plant history and record performed care actions.

The interface must communicate uncertainty and limitations clearly.

### 2.2 Authentication

Manages access to the application.

Its responsibilities include:
- Displaying the login interface.
- Receiving the owner's login credentials.
- Validating login requests through the authentication mechanism.
- Allowing access to the main application after successful authentication.
- Displaying clear feedback when authentication fails.

The authentication implementation and method remain subject to technical decisions during development.

### 2.3 Image Input

Receives images submitted by the owner and associates them with the selected plant record.

The owner must select an existing plant record or create a new one before inspection.

The component must not automatically match an image to an individual plant record.

### 2.4 AI Assessment

Processes submitted images to support:
- Plant identification within supported categories.
- Assessment of supported visible plant conditions.
- Identification of possible overlapping conditions when supported.
- Qualitative watering-need assessment when sufficient information is available.

The component must communicate uncertainty and must not claim to measure actual soil moisture from an ordinary image.

### 2.5 Plant Knowledge

Provides relevant reference information, including:
- Plant-care guidance.
- Watering methods.
- Common diseases and visible symptoms.
- Available treatment guidance.

Information should be based on documented sources and should not be invented when unavailable.

### 2.6 Conversational Assistant

Allows the owner to ask plant-related questions and receive explanations and care guidance in Arabic or English.

The assistant should use relevant available context, such as:
- The selected plant's information.
- Its latest inspection results.
- Previous inspection history.
- Owner-entered care actions.
- Documented plant-care knowledge.

The assistant should distinguish between recorded facts, AI predictions, and general reference information.

It must not invent missing information, present uncertain predictions as confirmed diagnoses, or guarantee treatment outcomes.

When information is insufficient, the assistant must clearly communicate the limitation and avoid making unsupported claims. It must not automatically initiate follow-up questions or request additional images. The owner may voluntarily provide more information during the conversation.

### 2.7 Recommendation Component

Uses available inspection results, plant information, and history to suggest possible next actions and prioritize plants that may need attention.

It must provide reasons for recommendations when available.

It must not guarantee treatment results or mark suggested actions as completed.

### 2.8 Plant Records

Stores and retrieves:
- Individual plant records.
- Previous inspection results and associated images.
- Owner-entered care actions.
- Recommendations and their confirmation status.
- Relevant information needed to maintain each plant's history.

Information must remain associated with the correct individual plant.

The database technology will be evaluated and selected during T03. The image-storage method will be evaluated and selected during T07. No specific database or image-storage technology is assumed at this stage.

## 3. Main Communication Flow

### 3.1 Login Flow

1. The owner opens the web application.
2. The application displays the login screen.
3. The owner enters the required login credentials.
4. The Authentication component processes the login request.
5. If authentication succeeds, the owner is granted access to the main application.
6. If authentication fails, the interface displays a clear error message and allows the owner to try again.

### 3.2 Plant Inspection Flow

1. The owner opens the web application and accesses the main application.
2. The owner selects an existing plant record or creates a new one.
3. The owner submits an image for the selected plant.
4. The Image Input component associates the image with the selected record.
5. The AI Assessment component processes the image.
6. Plant Knowledge provides relevant care information.
7. The Recommendation component prepares suggested next actions when possible.
8. The interface displays the assessment, limitations, and guidance.
9. The owner chooses whether to save the inspection result. If saved, Plant Records stores it and makes it available in the plant's history.
10. The owner can explicitly record any care action they perform.

### 3.3 Conversational Assistant Flow

1. The owner opens the assistant from the inspection results or plant details.
2. The owner asks a plant-related question in Arabic or English.
3. The system retrieves relevant information for the selected plant, when available.
4. The Conversational Assistant uses the available plant context and documented knowledge to prepare a response.
5. The interface displays the answer and communicates uncertainty or missing information when necessary.
6. The owner may continue the conversation or voluntarily provide additional information.

## 4. Architecture Diagram in Words

**Authentication flow:**

Owner → Login Interface → Authentication → Main Application

**Inspection flow:**

Owner → Web Interface → Image Input → AI Assessment → Plant Knowledge → Recommendation → Web Interface

**Conversational flow:**

Owner → Web Interface → Conversational Assistant → Plant Records and Plant Knowledge → Conversational Assistant → Web Interface

**Plant Records** stores and retrieves individual plant information, inspection history, images, care actions, and recommendations throughout the workflow.

## 5. Constraints and Open Decisions

- The first version will be a responsive web application.
- The primary device for initial use and testing is an Android smartphone through a web browser.
- The login screen is the first screen displayed when accessing the application.
- Authentication is required before accessing the main application.
- The owner manually selects the individual plant record before inspection.
- The system will use only documented supported plant and condition categories.
- Ordinary images cannot provide actual soil-moisture measurements.
- The conversational assistant must use available information and communicate uncertainty.
- The assistant must not automatically initiate follow-up questions or request additional images.
- IoT and sensor integration are deferred.
- The database technology will be selected during T03.
- The image-storage method will be selected during T07.
- The authentication implementation, model deployment method, conversational AI approach, and hosting platform are still undecided.